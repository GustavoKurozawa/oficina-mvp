# 🚗 AutoTech - Oficina Mecânica (MVP)

Um sistema completo em padrão SaaS focado no **Gerenciamento de Oficina Mecânica, Controle de Estoque de Peças e Emissão de Orçamentos em PDF**. 

Este projeto foi construído na arquitetura **Clean Architecture** (Arquitetura Limpa), visando a separação total entre as regras de negócio de domínio (Serviços) e a Interface de interação (FastAPI / Frontend / Banco de Dados). Dessa forma, a manutenção e a escalabilidade são garantidas para o futuro.

## 🛠 Stack Tecnológica

* **Linguagem Backend:** Python 3.12+
* **Framework Web (API & Rotas HTML):** FastAPI + Uvicorn
* **Banco de Dados & ORM:** SQLite nativo e SQLAlchemy (pronto para migração limpa ao PostgreSQL)
* **Design Pattern:** Clean Architecture Simplificada (Serviços independentes e injetáveis)
* **Frontend:** Single Page Application (SPA) reativo usando **Vanilla Javascript** e **Vanilla CSS**
* **Estética Visual Web:** Tema Dark com *Glassmorphism* moderno (cartões translúcidos e efeitios de blur com reatividade nativa e harmonia visual premium).
* **Geração de PDF:** Motor *xhtml2pdf* puro consumindo templates desenhados baseados em **Jinja2**.

## 🏗 Arquitetura do Projeto

O código-fonte foi separado com a seguinte hierarquia de responsabilidades:

```text
oficina_mvp/
├── app.py                     # Entrypoint do FastAPI: Orquestra endpoints Restful, HTML e JSON
├── main.py                    # Script opcional para popular o DB localmente via Terminal e teste de transações
├── requirements.txt           # Manifesto de bibliotecas e dependências da aplicação
├── templates/
│   ├── index.html             # UI Base do Cliente (Dashboard Interativo via Abas)
│   └── orcamento.html         # O Layout de Impressão oficial (Recibo Físico em PDF) da Oficina
├── static/
│   ├── css/style.css          # Estilos fluídos focado em Design UI Premium 
│   └── js/app.js              # Cérebro do Frontend via Fetch API conversando assíncronamente com o backend
└── src/
    ├── database.py            # Instalação do Engine do SQLAlchemy e Session Maker Local
    ├── models.py              # Definição Declarativa das Tabelas SQL e Relacionamentos das Entidades
    └── services/              # Camada Transacional Core - Isolada do Sistema Web:
        ├── estoque_service.py # Regras: Fluxo de peças e CRUD de estoque
        ├── orcamento_service.py # Transacional: Abatimento atômico do estoque + Instanciação de Orçamentos
        └── pdf_service.py     # Injeção de dados no Motor PDF isolado
```

### 🔒 Controle Transacional Seguro (ACID)
Na hora do "Point-of-Sale", o sistema engatilha a venda no core transacional do `orcamento_service.py`. 
Caso o usuário requisite a inserção de uma peça ao orçamento que estoure o limite do banco do **estoque ativo**, a API rejeita dinamicamente, lança uma `Exception` capturada como Erro 400 Web e executa um **Rollback total** no Banco SQlite automágicamente para o status prévio, não consolidando orçamentos quebrados.

## 💻 Instruções Rápidas de Deploy

1. Crie seu ambiente de isolamento Python "venv":
```bash
python -m venv venv
```

2. Ative sua VENV localmente:
```bash
# Usuários Windows (Powershell/CMD):
.\venv\Scripts\activate
# Usuários MacOS/Linux:
source venv/bin/activate
```

3. Instale o manifesto de dependências construído:
```bash
pip install -r requirements.txt
```

4. Suba o servidor Web de Produção Uvicorn no Painel:
```bash
uvicorn app:app --reload
```

5. O link será disponibilizado no seu Terminal. Para testar sem instalar nada a mais, acesse via Browser: [http://127.0.0.1:8000](http://127.0.0.1:8000). 
   - *Nota: Na primeira vez carregada, a biblioteca SQLAlchemy vai se acoplar dinamicamente e compor o arquivo físico SQLite `oficina.db` na raiz da pasta automaticamente sem exigir migrations avulsas.*
