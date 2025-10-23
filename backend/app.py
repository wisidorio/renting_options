import os
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from .config import settings
from .database import Base, engine, get_db
from . import models, schemas, services


# Table creation moved to startup with retries (see below)

app = FastAPI(title="Busca Aluguel API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.on_event("startup")
def _startup_init_db():
    # Try to connect and create tables with retries to avoid startup race or transient drops
    import time
    from sqlalchemy import text

    max_attempts = 8
    delay = 0.5
    last_err = None
    for attempt in range(1, max_attempts + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(bind=engine)
            return
        except Exception as e:
            last_err = e
            time.sleep(delay)
            delay = min(delay * 2, 5)
    # If we get here, surface the last error to logs; app will still start so /health can be checked
    import logging
    logging.getLogger(__name__).error("Falha ao conectar no MySQL na inicialização: %s", last_err)


@app.get("/config/local_desejado", response_model=schemas.LocalDesejado)
def get_local_desejado():
    return schemas.LocalDesejado(
        nome=settings.LOCAL_DESEJADO_NOME,
        latitude=settings.LOCAL_DESEJADO_LAT,
        longitude=settings.LOCAL_DESEJADO_LNG,
    )


@app.put("/config/local_desejado", response_model=schemas.LocalDesejado)
def set_local_desejado(payload: schemas.LocalDesejadoUpdate, db: Session = Depends(get_db)):
    # Update in-memory settings for runtime session; users should also update .env for persistence
    if payload.nome is not None:
        settings.LOCAL_DESEJADO_NOME = payload.nome
    if payload.latitude is not None:
        settings.LOCAL_DESEJADO_LAT = payload.latitude
    if payload.longitude is not None:
        settings.LOCAL_DESEJADO_LNG = payload.longitude

    if payload.recalcular_distancias:
        services.recalcular_distancias(db, (
            settings.LOCAL_DESEJADO_LAT, settings.LOCAL_DESEJADO_LNG
        ))

    return schemas.LocalDesejado(
        nome=settings.LOCAL_DESEJADO_NOME,
        latitude=settings.LOCAL_DESEJADO_LAT,
        longitude=settings.LOCAL_DESEJADO_LNG,
    )


@app.post("/imoveis", response_model=schemas.ImovelCreateResult)
def criar_imovel(payload: schemas.ImovelIn, db: Session = Depends(get_db)):
    existente = services.buscar_por_link(db, payload.link_acesso)
    if existente:
        return schemas.ImovelCreateResult(
            mensagem="Já existe",
            imovel=schemas.ImovelOut.model_validate(existente),
        )

    imovel = services.criar_imovel(
        db=db,
        data=payload,
        local_desejado=(settings.LOCAL_DESEJADO_LAT, settings.LOCAL_DESEJADO_LNG),
    )
    return schemas.ImovelCreateResult(
        mensagem="Criado",
        imovel=schemas.ImovelOut.model_validate(imovel)
    )


@app.get("/imoveis", response_model=List[schemas.ImovelOut])
def listar_imoveis(
    db: Session = Depends(get_db),
    search: Optional[str] = None,
    min_area: Optional[float] = None,
    max_area: Optional[float] = None,
    min_valor_pacote: Optional[float] = None,
    max_valor_pacote: Optional[float] = None,
    max_distancia: Optional[float] = None,
    ids: Optional[str] = Query(None, description="Lista de IDs separados por vírgula"),
    sort_by: Optional[str] = Query(None, pattern="^(valor_pacote|distancia_local_desejado|area)$"),
    sort_order: Optional[str] = Query("asc", pattern="^(asc|desc)$"),
):
    ids_list = [int(x) for x in ids.split(",")] if ids else None
    return [
        schemas.ImovelOut.model_validate(x)
        for x in services.listar_filtrado(
            db,
            search=search,
            min_area=min_area,
            max_area=max_area,
            min_valor_pacote=min_valor_pacote,
            max_valor_pacote=max_valor_pacote,
            max_distancia=max_distancia,
            ids=ids_list,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    ]


@app.post("/imoveis/recalcular_distancias")
def recalc(db: Session = Depends(get_db)):
    services.recalcular_distancias(db, (
        settings.LOCAL_DESEJADO_LAT, settings.LOCAL_DESEJADO_LNG
    ))
    return {"status": "ok"}


@app.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    import csv
    from io import StringIO
    rows = services.listar_filtrado(db)
    headers = [
        "id","link_acesso","local","area","valor_aluguel","valor_condominio","valor_iptu","valor_pacote","latitude","longitude","distancia_local_desejado"
    ]
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for r in rows:
        writer.writerow([
            r.id, r.link_acesso, r.local, r.area, r.valor_aluguel, r.valor_condominio,
            r.valor_iptu, r.valor_pacote, r.latitude, r.longitude, r.distancia_local_desejado
        ])
    return buf.getvalue()
