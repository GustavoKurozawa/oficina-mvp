from sqlalchemy.orm import Session
from src.models import Peca

class EstoqueService:
    @staticmethod
    def cadastrar_peca(db: Session, sku: str, nome: str, qte: int, custo: float, venda: float):
        nova_peca = Peca(sku=sku, nome=nome, quantidade_estoque=qte, preco_custo=custo, preco_venda=venda)
        db.add(nova_peca)
        db.commit()
        db.refresh(nova_peca)
        return nova_peca

    @staticmethod
    def alertar_estoque_minimo(db: Session, limite: int = 5):
        pecas_baixas = db.query(Peca).filter(Peca.quantidade_estoque <= limite).all()
        return pecas_baixas
