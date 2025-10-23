from math import radians, sin, cos, sqrt, atan2
from typing import Iterable, List, Optional, Sequence, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_, asc, desc

from . import models, schemas


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


def calcular_valor_pacote(valor_aluguel: Optional[float], valor_condominio: Optional[float], valor_iptu: Optional[float]) -> float:
    return float((valor_aluguel or 0) + (valor_condominio or 0) + (valor_iptu or 0))


def buscar_por_link(db: Session, link_acesso: str) -> Optional[models.Imovel]:
    return db.query(models.Imovel).filter(models.Imovel.link_acesso == str(link_acesso)).first()


def criar_imovel(db: Session, data: schemas.ImovelIn, local_desejado: Tuple[float, float]) -> models.Imovel:
    lat_d, lng_d = local_desejado
    distancia = haversine_km(data.latitude, data.longitude, lat_d, lng_d)
    valor_pacote = calcular_valor_pacote(data.valor_aluguel, data.valor_condominio, data.valor_iptu)

    imovel = models.Imovel(
        link_acesso=str(data.link_acesso),
        local=data.local,
        area=data.area,
        valor_aluguel=data.valor_aluguel,
        valor_condominio=data.valor_condominio,
        valor_iptu=data.valor_iptu,
        valor_pacote=valor_pacote,
        latitude=data.latitude,
        longitude=data.longitude,
        distancia_local_desejado=distancia,
    )
    db.add(imovel)
    db.commit()
    db.refresh(imovel)
    return imovel


def listar_filtrado(
    db: Session,
    search: Optional[str] = None,
    min_area: Optional[float] = None,
    max_area: Optional[float] = None,
    min_valor_pacote: Optional[float] = None,
    max_valor_pacote: Optional[float] = None,
    max_distancia: Optional[float] = None,
    ids: Optional[Sequence[int]] = None,
    sort_by: Optional[str] = None,
    sort_order: Optional[str] = None,
) -> List[models.Imovel]:
    q = db.query(models.Imovel)

    if ids:
        q = q.filter(models.Imovel.id.in_(ids))
    if search:
        like = f"%{search}%"
        q = q.filter(or_(models.Imovel.local.like(like), models.Imovel.link_acesso.like(like)))
    if min_area is not None:
        q = q.filter(models.Imovel.area >= min_area)
    if max_area is not None:
        q = q.filter(models.Imovel.area <= max_area)
    if min_valor_pacote is not None:
        q = q.filter(models.Imovel.valor_pacote >= min_valor_pacote)
    if max_valor_pacote is not None:
        q = q.filter(models.Imovel.valor_pacote <= max_valor_pacote)
    if max_distancia is not None:
        q = q.filter(models.Imovel.distancia_local_desejado <= max_distancia)

    if sort_by:
        col = getattr(models.Imovel, sort_by)
        q = q.order_by(asc(col) if sort_order == "asc" else desc(col))

    return q.all()


def recalcular_distancias(db: Session, local_desejado: Tuple[float, float]):
    lat_d, lng_d = local_desejado
    imoveis = db.query(models.Imovel).all()
    for i in imoveis:
        i.distancia_local_desejado = haversine_km(i.latitude, i.longitude, lat_d, lng_d)
    db.commit()

