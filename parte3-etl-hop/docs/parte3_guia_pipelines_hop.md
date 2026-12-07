# Guia das Pipelines no Apache Hop

## Ordem do workflow (`wf_carga_dw.hwf`)

```text
START -> pl_stage_csv -> pl_stage_postgres -> pl_stage_mongodb
      -> pl_dim_departamento -> pl_dim_semestre -> pl_dim_disciplina
      -> pl_dim_professor -> pl_fato_turma
```

## Pipelines de staging

| Pipeline | Origem | Tabelas em `stg` |
|---|---|---|
| `pl_stage_csv` | 10 arquivos em `data/ufs_csv/` | `turmas_2020`..`turmas_2026`, `unidades`, `componentes`, `docentes` e view `turmas` |
| `pl_stage_postgres` | Conexão `universidade` (`bd_aula`) | `pg_departamento`, `pg_disciplina`, `pg_professor`, `pg_turma`, `pg_leciona`, `pg_cursa` |
| `pl_stage_mongodb` | Conexão `mongo` (`universidade_nosql`) | `mongo_departamento`, `mongo_disciplina`, `mongo_usuario`, `mongo_professor`, `mongo_turma`, `mongo_leciona`, `mongo_cursa` |

## Dimensões e Fato

- **`pl_dim_departamento`**: consolida siglas de `stg.unidades` (prioridade 1), `stg.pg_departamento` (2), `stg.mongo_departamento` (3), códigos extras de `stg.componentes` (4) e a entrada `ND`.
- **`pl_dim_semestre`**: reúne pares distintos `(ano, periodo)` dos CSVs, de `stg.pg_turma` e de `stg.mongo_turma`.
- **`pl_dim_disciplina`**: consolida componentes de graduação (`nivel = 'G'`), `stg.pg_disciplina` e `stg.mongo_disciplina`, vinculando ao departamento correspondente ou `ND` e preservando `cr_total` com `COALESCE`.
- **`pl_dim_professor`**: une cadastro oficial de `stg.docentes`, `stg.pg_professor`, `stg.mongo_professor` (com `stg.mongo_usuario`) e nomes extras citados em `stg.turmas`. Converte `DE`, `40h` e `20h` para o padrão dos CSVs e preserva atributos já preenchidos no `ON CONFLICT`.
- **`pl_fato_turma`**: integra `stg.turmas` (`situacao_turma = 'CONSOLIDADA'`), turmas com docência e notas do PostgreSQL e do MongoDB (`'TURMA ' || lpad(numero, 2, '0')`). Calcula `media_notas`, `num_aprovados` (`nota >= 5`) e `num_reprovados` (`nota < 5`) quando houver notas, preservando métricas no `ON CONFLICT`.
