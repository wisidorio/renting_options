from typing import Optional
from pydantic import BaseModel, Field, HttpUrl
from pydantic import ConfigDict


class ImovelBase(BaseModel):
    link_acesso: HttpUrl
    local: str = Field(..., description="Endereço ou descrição do local")
    area: Optional[float] = Field(None, ge=0)
    valor_aluguel: Optional[float] = Field(None, ge=0)
    valor_condominio: Optional[float] = Field(None, ge=0)
    valor_iptu: Optional[float] = Field(None, ge=0)
    latitude: float
    longitude: float


class ImovelIn(ImovelBase):
    pass


class ImovelOut(BaseModel):
    id: int
    link_acesso: str
    local: str
    area: Optional[float]
    valor_aluguel: Optional[float]
    valor_condominio: Optional[float]
    valor_iptu: Optional[float]
    valor_pacote: Optional[float]
    latitude: float
    longitude: float
    distancia_local_desejado: Optional[float]

    model_config = ConfigDict(from_attributes=True)


class ImovelCreateResult(BaseModel):
    mensagem: str
    imovel: ImovelOut


class LocalDesejado(BaseModel):
    nome: str
    latitude: float
    longitude: float


class LocalDesejadoUpdate(BaseModel):
    nome: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    recalcular_distancias: bool = False
