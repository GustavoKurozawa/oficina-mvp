import os
import sys

# Corrige o import path para acessar a pasta src inteira do banco de dados
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from src.database import engine, get_db
from src.models import Base, Cliente, Veiculo, Peca, Orcamento, ItemOrcamento
from src.services.estoque_service import EstoqueService
from src.services.orcamento_service import OrcamentoService
from src.services.pdf_service import PDFService

app = FastAPI(title="Oficina MVP Web App")

# Criar pastas para o FastAPI servir estáticos antes do app iniciar
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Inicia o SQLite com as tabelas, se ainda não estiver criado
Base.metadata.create_all(bind=engine)


# ---- Schemas do FastAPI para Recebimento JSON ----

class ClienteCreate(BaseModel):
    nome: str
    telefone: str
    documento: str

class VeiculoCreate(BaseModel):
    placa: str
    modelo: str
    ano: int
    cliente_id: int

class PecaCreate(BaseModel):
    sku: str
    nome: str
    qte: int
    custo: float
    venda: float

class ItemOrcamentoCreate(BaseModel):
    peca_id: int
    quantidade: int

class OrcamentoCreate(BaseModel):
    veiculo_id: int
    mao_de_obra: float
    itens: List[ItemOrcamentoCreate]


# ---- Rota do Frontend ----

@app.get("/", response_class=HTMLResponse)
def index_ui(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


# ---- Rotas API RESTful ----

@app.get("/api/clientes")
def get_clientes(db: Session = Depends(get_db)):
    return db.query(Cliente).all()

@app.post("/api/clientes")
def create_cliente(cli: ClienteCreate, db: Session = Depends(get_db)):
    db_cliente = Cliente(nome=cli.nome, telefone=cli.telefone, documento=cli.documento)
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@app.get("/api/veiculos")
def get_veiculos(db: Session = Depends(get_db)):
    veiculos = db.query(Veiculo).all()
    # Enviamos também o nome do cliente associado para a interface facilitar as opções
    return [
        {
            "id": v.id, "placa": v.placa, "modelo": v.modelo, "ano": v.ano, 
            "cliente": v.cliente.nome if v.cliente else "N/A"
        } for v in veiculos
    ]

@app.post("/api/veiculos")
def create_veiculo(veiculo: VeiculoCreate, db: Session = Depends(get_db)):
    db_veic = Veiculo(**veiculo.model_dump())
    db.add(db_veic)
    db.commit()
    db.refresh(db_veic)
    return db_veic

@app.get("/api/pecas")
def get_pecas(db: Session = Depends(get_db)):
    return db.query(Peca).all()

@app.post("/api/pecas")
def create_peca(peca: PecaCreate, db: Session = Depends(get_db)):
    return EstoqueService.cadastrar_peca(
        db, sku=peca.sku, nome=peca.nome, qte=peca.qte, custo=peca.custo, venda=peca.venda
    )

@app.get("/api/orcamentos")
def get_orcamentos(db: Session = Depends(get_db)):
    orcamentos = db.query(Orcamento).all()
    return [{
        "id": o.id,
        "data": o.data_criacao,
        "status": o.status,
        "veiculo": o.veiculo.modelo,
        "placa": o.veiculo.placa,
        "total": o.valor_total
    } for o in orcamentos]

@app.post("/api/orcamentos")
def create_orcamento(orc: OrcamentoCreate, db: Session = Depends(get_db)):
    # Converte o Pydantic BaseModel List para os list of dicts que nosso Service espera
    itens_dict = [{"peca_id": i.peca_id, "quantidade": i.quantidade} for i in orc.itens]
    try:
        # A Mágica de Rollback e transação de Estoque é feita totalmente aqui no Service
        novo = OrcamentoService.criar_orcamento(db, orc.veiculo_id, orc.mao_de_obra, itens_dict)
        return {"id": novo.id, "total": novo.valor_total}
    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/orcamentos/{orc_id}/pdf")
def baixar_pdf(orc_id: int, db: Session = Depends(get_db)):
    orcamento = db.query(Orcamento).filter(Orcamento.id == orc_id).first()
    if not orcamento:
        raise HTTPException(status_code=404, detail="Orçamento não encontrado no sistema.")
    
    veiculo = orcamento.veiculo
    cliente = veiculo.cliente
    itens_com_peca = db.query(ItemOrcamento).filter(ItemOrcamento.orcamento_id == orcamento.id).all()
    
    pdf_service = PDFService()
    caminho_pdf = f"orcamento_exportado_oficina_mvp_{orcamento.id}.pdf"
    
    pdf_service.gerar_pdf_orcamento(
        orcamento=orcamento, 
        veiculo=veiculo, 
        cliente=cliente, 
        itens_com_peca=itens_com_peca, 
        output_path=caminho_pdf
    )
    
    return FileResponse(caminho_pdf, media_type='application/pdf', filename=caminho_pdf)
