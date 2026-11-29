# Parte 2 - Modelagem NoSQL, Migração e CRUD (MongoDB / AWS)

Aplicação em Python com `pymongo` para modelar, validar, migrar e executar operações CRUD nas coleções `usuario`, `estudante`, `vinculo` e `curso` no **MongoDB hospedado na AWS**, conectando-se diretamente à entrega da Parte 1 (PostgreSQL na AWS RDS).

## Pré-requisitos

- Python 3.10+
- Instância MongoDB hospedada na AWS (**MongoDB Atlas M0** em `us-east-1`/`sa-east-1` ou **EC2 com Docker**)
- Instância PostgreSQL da Parte 1 (AWS RDS) acessível para a migração inicial

## Configuração

1. Crie e ative o ambiente virtual:

```bash
cd parte2-crud-mongodb
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Copie `.env.example` para `.env` e preencha `MONGO_URI` e as credenciais do PostgreSQL (Parte 1):

```bash
cp .env.example .env
```

## Inicialização do esquema e índices no MongoDB

Cria todas as coleções com `$jsonSchema` (`required`, `bsonType`, `enum`, `minimum`, `pattern`) e índices únicos (`unique=True`):

```bash
python -m src.init_mongo
```

## Migração inicial (PostgreSQL -> MongoDB)

Lê todas as 10 tabelas do esquema `universidade` no PostgreSQL (Parte 1) e popula o MongoDB de forma idempotente:

```bash
python -m src.migrate_from_postgres
```

## Execução do CRUD interativo

```bash
python -m src.main
```

## Testes

```bash
pytest
```
