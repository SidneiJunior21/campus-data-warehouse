# Parte 1 - CRUD Relacional (PostgreSQL / AWS RDS)

Aplicação em Python com `psycopg2` para executar operações de inserção, consulta, atualização e remoção nas tabelas `usuario`, `professor`, `turma` e `leciona` do esquema `universidade`.

## Pré-requisitos

- Python 3.10+
- Instância PostgreSQL (AWS RDS) acessível pela rede

## Configuração

1. Crie e ative o ambiente virtual:

```bash
cd parte1-crud-postgres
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

3. Copie `.env.example` para `.env` e preencha os dados da sua instância PostgreSQL na AWS RDS:

```bash
cp .env.example .env
```

## Inicialização do banco

Para criar o esquema `universidade`, todas as tabelas e os dados iniciais a partir de `docs/universidade.sql`:

```bash
python -m src.init_db
```

## Execução

```bash
python -m src.main
```

## Testes

```bash
pytest
```
