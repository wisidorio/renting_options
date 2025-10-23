from sqlalchemy import Column, Integer, String, Float, Numeric, UniqueConstraint
from .database import Base


class Imovel(Base):
    __tablename__ = "imoveis"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    link_acesso = Column(String(512), nullable=False, unique=True, index=True)
    local = Column(String(512), nullable=False)
    area = Column(Float, nullable=True)
    valor_aluguel = Column(Float, nullable=True)
    valor_condominio = Column(Float, nullable=True)
    valor_iptu = Column(Float, nullable=True)
    valor_pacote = Column(Float, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    distancia_local_desejado = Column(Float, nullable=True)

    __table_args__ = (
        UniqueConstraint('link_acesso', name='uq_imovel_link'),
    )

