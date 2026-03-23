from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Cliente(Base):
    __tablename__ = 'clientes'
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    telefone = Column(String(20))
    documento = Column(String(20), unique=True)
    
    veiculos = relationship("Veiculo", back_populates="cliente")

class Veiculo(Base):
    __tablename__ = 'veiculos'
    
    id = Column(Integer, primary_key=True, index=True)
    placa = Column(String(10), unique=True, nullable=False)
    modelo = Column(String(50))
    ano = Column(Integer)
    cliente_id = Column(Integer, ForeignKey('clientes.id'))
    
    cliente = relationship("Cliente", back_populates="veiculos")
    orcamentos = relationship("Orcamento", back_populates="veiculo")

class Peca(Base):
    __tablename__ = 'pecas'
    
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    nome = Column(String(100), nullable=False)
    quantidade_estoque = Column(Integer, default=0)
    preco_custo = Column(Float, default=0.0)
    preco_venda = Column(Float, nullable=False)

class Orcamento(Base):
    __tablename__ = 'orcamentos'
    
    id = Column(Integer, primary_key=True, index=True)
    veiculo_id = Column(Integer, ForeignKey('veiculos.id'))
    data_criacao = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default='Aguardando Aprovação') # Aguardando Aprovação, Aprovado, Concluído, Cancelado
    valor_mao_de_obra = Column(Float, default=0.0)
    valor_total = Column(Float, default=0.0)
    
    veiculo = relationship("Veiculo", back_populates="orcamentos")
    itens = relationship("ItemOrcamento", back_populates="orcamento", cascade="all, delete-orphan")

class ItemOrcamento(Base):
    __tablename__ = 'itens_orcamento'
    
    id = Column(Integer, primary_key=True, index=True)
    orcamento_id = Column(Integer, ForeignKey('orcamentos.id'))
    peca_id = Column(Integer, ForeignKey('pecas.id'))
    quantidade = Column(Integer, nullable=False)
    valor_unitario = Column(Float, nullable=False)
    
    orcamento = relationship("Orcamento", back_populates="itens")
    peca = relationship("Peca")
