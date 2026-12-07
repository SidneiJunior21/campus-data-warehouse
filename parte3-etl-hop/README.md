# Parte 3 — Integração de dados com Apache Hop

## Estrutura

- `data/ufs_csv/`: dez CSVs originais do portal `dados.ufs.br` (turmas de 2020 a 2026).
- `pipeline/`: oito pipelines de extração, staging e carga (CSV, PostgreSQL e MongoDB).
- `workflows/wf_carga_dw.hwf`: execução sequencial completa de staging, dimensões e fato.
- `metadata/`: conexões `dw` (DW PostgreSQL RDS), `universidade` (PostgreSQL Parte 1 RDS) e `mongo` (MongoDB Parte 2).
- `project-config.json`: configuração do projeto Hop e variáveis padrão.
- `sql/`: criação do esquema estrela, staging e validação.
- `docs/parte3_guia_pipelines_hop.md`: detalhamento das pipelines e regras de integração.

## Como executar

1. No PostgreSQL da AWS RDS, execute `sql/parte3_esquema_estrela.sql` (Passo 1 no banco `postgres` para criar `dw_universidade` e o usuário `etl_hop`, e Passo 2 conectado em `dw_universidade` para criar o schema `dw` e a linha `ND`).
2. Conectado em `dw_universidade` como usuário master, execute `sql/preparar_staging.sql` para criar o schema `stg` e as tabelas de staging de CSV, PostgreSQL e MongoDB.
3. No Apache Hop (versão 2.20.0), abra o projeto apontando para `parte3-etl-hop/` usando `project-config.json`.
4. Preencha as variáveis de senha (e credenciais do MongoDB, se aplicável) no ambiente do Hop (`DW_PASSWORD`, `UNI_PASSWORD`, `MONGO_HOST`, `MONGO_USER`, `MONGO_PASSWORD`, `MONGO_URI`), usando `.env.example` como referência.
5. Teste as três conexões em Metadata (`dw`, `universidade` e `mongo`).
6. Abra `workflows/wf_carga_dw.hwf` e execute com a configuração `local`.
7. Execute `sql/validacao.sql` no `dw_universidade` para conferir as contagens por tabela, semestre e fonte (`CSV`, `POSTGRES`, `MONGODB`).

## Regras de integração

- **Prioridade entre fontes**: `CSV > POSTGRES > MONGODB` nas dimensões; na tabela fato (`dw.fato_turma`), registros com métricas de notas disponíveis têm prioridade para não sobrescrever `media_notas`, `num_aprovados` e `num_reprovados` com `NULL`.
- **Normalização**: `TURMA 01` é padronizado a partir de `numero` das fontes relacionais/NoSQL; `tipo_jornada_trabalho` e `formacao` são convertidos para o padrão em maiúsculas dos CSVs.
- **Métricas**: `num_aprovados` conta notas `>= 5` e `num_reprovados` conta notas `< 5`. Linhas vindas apenas dos CSVs mantêm média, aprovados e reprovados como `NULL`.
