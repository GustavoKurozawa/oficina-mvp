from sqlalchemy.orm import Session
from src.models import Orcamento, ItemOrcamento, Peca
from datetime import datetime

class OrcamentoService:
    @staticmethod
    def criar_orcamento(db: Session, veiculo_id: int, mao_de_obra: float, itens: list):
        """
        itens expects a list of dicts: [{'peca_id': int, 'quantidade': int}]
        """
        try:
            novo_orcamento = Orcamento(
                veiculo_id=veiculo_id,
                valor_mao_de_obra=mao_de_obra,
                status='Aguardando Aprovação',
                data_criacao=datetime.utcnow()
            )
            db.add(novo_orcamento)
            db.flush() # Insert to get the Orcamento ID
            
            valor_total_pecas = 0.0
            
            for item in itens:
                # with_for_update() gives a row lock for concurrency safety where possible
                peca = db.query(Peca).with_for_update().filter(Peca.id == item['peca_id']).first()
                if not peca:
                    raise ValueError(f"Peça com ID {item['peca_id']} não encontrada.")
                
                if peca.quantidade_estoque < item['quantidade']:
                    raise ValueError(f"Estoque insuficiente para a peça '{peca.nome}'. Solicitado: {item['quantidade']}, Disponível: {peca.quantidade_estoque}")
                
                # Abater estoque imediatamente na mesma transação
                peca.quantidade_estoque -= item['quantidade']
                
                valor_unitario = peca.preco_venda
                valor_total_pecas += (valor_unitario * item['quantidade'])
                
                novo_item = ItemOrcamento(
                    orcamento_id=novo_orcamento.id,
                    peca_id=peca.id,
                    quantidade=item['quantidade'],
                    valor_unitario=valor_unitario
                )
                db.add(novo_item)
            
            novo_orcamento.valor_total = valor_total_pecas + mao_de_obra
            
            db.commit()
            db.refresh(novo_orcamento)
            return novo_orcamento
            
        except Exception as e:
            db.rollback()
            raise e
