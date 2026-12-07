# Parte 2 - Modelagem NoSQL, Migração e CRUD (MongoDB / AWS)

Aplicação em Python com `pymongo` para modelar todas as 16 tabelas do esquema `universidade` em coleções MongoDB, migrar os dados do PostgreSQL (Parte 1) e executar operações CRUD em `usuario`, `estudante`, `vinculo` e `curso`.

## Pré-requisitos

- Python 3.10+
- Instância MongoDB hospedada na AWS
- Instância PostgreSQL da Parte 1 (AWS RDS) acessível para a migração inicial

## Configuração

1. Crie e ative o ambiente virtual e instale as dependências:

```bash
cd parte2-crud-mongodb
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copie `.env.example` para `.env` e preencha `MONGO_URI` e as credenciais do PostgreSQL (Parte 1).

## Inicialização e migração

```bash
python -m src.init_mongo

# Opção A: migrar direto do PostgreSQL (Parte 1 / RDS)
python -m src.migrate_from_postgres

# Opção B: carregar direto de docs/universidade.sql (sem depender do PostgreSQL)
python -m src.migrate_from_postgres --from-sql
```

## Execução

```bash
python -m src.main
```

## Testes

```bash
pytest
```
