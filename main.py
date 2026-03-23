import os
import sys

# Corrige o path import para a pasta src
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database import engine, SessionLocal
from src.models import Base, Cliente, Veiculo, Peca, ItemOrcamento
from src.services.estoque_service import EstoqueService
from src.services.orcamento_service import OrcamentoService
from src.services.pdf_service import PDFService

# 1. Cria as tabelas do SQLite
Base.metadata.create_all(bind=engine)

def popular_banco_se_vazio(db):
    if db.query(Cliente).first() is None:
        c1 = Cliente(nome="João Silva", telefone="(11) 99999-9999", documento="123.456.789-00")
        db.add(c1)
        db.commit()
        
        v1 = Veiculo(placa="ABC1234", modelo="Honda Civic", ano=2020, cliente_id=c1.id)
        db.add(v1)
        db.commit()
        
        EstoqueService.cadastrar_peca(db, sku="V001", nome="Vela de Ignição BPR7E", qte=10, custo=20.0, venda=45.0)
        EstoqueService.cadastrar_peca(db, sku="O001", nome="Óleo Motor 5W30 1L", qte=20, custo=30.0, venda=60.0)
        print("Banco de dados local criado e populado com dados iniciais.")

def main():
    db = SessionLocal()
    
    # Prepara DB pseudo-real
    popular_banco_se_vazio(db)
    
    # 2. Vamos criar um orçamento e ver o controle transacional do estoque
    print("\n--- TESTE 1: CRIANDO ORÇAMENTO ---")
    veiculo = db.query(Veiculo).first()
    vela = db.query(Peca).filter(Peca.sku == "V001").first()
    oleo = db.query(Peca).filter(Peca.sku == "O001").first()
    
    print(f"Estoque Antes: Vela={vela.quantidade_estoque}, Óleo={oleo.quantidade_estoque}")
    
    # Requisitando 4 velas e 4 litros de óleo
    itens_pedido = [
        {"peca_id": vela.id, "quantidade": 4},
        {"peca_id": oleo.id, "quantidade": 4}
    ]
    
    try:
        orcamento = OrcamentoService.criar_orcamento(
            db=db, 
            veiculo_id=veiculo.id, 
            mao_de_obra=200.0, 
            itens=itens_pedido
        )
        print(f"Orçamento criado com Sucesso! ID: {orcamento.id} - Total: R$ {orcamento.valor_total}")
    except Exception as e:
        print(f"Erro ao criar orçamento: {e}")
        
    db.refresh(vela)
    db.refresh(oleo)
    print(f"Estoque Depois: Vela={vela.quantidade_estoque}, Óleo={oleo.quantidade_estoque}")
    
    # 3. Testando falha transacional (pedindo peças além da conta)
    print("\n--- TESTE 2: TESTANDO ROLLBACK TRANSCIONAL DEV (SEM ESTOQUE SUFICIENTE) ---")
    itens_falhos = [
        {"peca_id": vela.id, "quantidade": 10} # Restam apenas 6 após a primeira transação
    ]
    
    try:
        OrcamentoService.criar_orcamento(db=db, veiculo_id=veiculo.id, mao_de_obra=100.0, itens=itens_falhos)
    except Exception as e:
        print(f"[CATCH] Erro capturado e Orçamento Abortado: {e}")
        
    db.refresh(vela)
    print(f"Estoque Após Rollback (Deve continuar o mesmo - 6): Vela={vela.quantidade_estoque}")
    
    # 4. Geração do PDF usando o motor PDFService
    print("\n--- TESTE 3: GERANDO PDF ---")
    if 'orcamento' in locals():
        cliente = veiculo.cliente
        itens_com_peca = db.query(ItemOrcamento).filter(ItemOrcamento.orcamento_id == orcamento.id).all()
        
        pdf_service = PDFService()
        caminho_pdf = pdf_service.gerar_pdf_orcamento(
            orcamento=orcamento, 
            veiculo=veiculo, 
            cliente=cliente, 
            itens_com_peca=itens_com_peca,
            output_path="orcamento_output.pdf"
        )
        print(f"PDF gerado e renderizado com sucesso em: {caminho_pdf}")

    db.close()

if __name__ == "__main__":
    main()
