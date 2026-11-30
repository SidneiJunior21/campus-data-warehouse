# Parte 3 - Data Warehouse (Esquema Estrela) e ETL com Apache Hop

Constrói um data warehouse em **esquema estrela** no PostgreSQL (AWS RDS) sobre as turmas de graduação da UFS e
o preenche com pipelines do **Apache Hop**, integrando três fontes:

- **PostgreSQL** (parte 1): schema `universidade`.
- **MongoDB** (parte 2): banco `universidade_nosql`.
- **CSVs do [dados.ufs.br](https://dados.ufs.br/group/ensino)**: Unidades Acadêmicas, Componentes Curriculares, Docentes e Turmas de 2020 a 2026.

## Modelo (schema `dw`)

| Tabela | Tipo | Chave de negócio |
|---|---|---|
| `dim_departamento` | dimensão | `codigo` (sigla) |
| `dim_semestre` | dimensão | `ano`, `periodo` |
| `dim_disciplina` | dimensão | `codigo` |
| `dim_professor` | dimensão | `nome` |
| `fato_turma` | fato | `sk_professor`, `sk_disciplina`, `sk_semestre`, `codigo_turma` |

A fato tem **uma linha por turma × professor**, com as métricas `num_matriculados`, `media_notas`,
`num_aprovados` (nota ≥ 5) e `num_reprovados` (nota < 5). As três últimas ficam `NULL` quando não há notas
(os CSVs de turmas não trazem notas; só as fontes PostgreSQL e MongoDB trazem, via `cursa`).

## Estrutura da pasta

```
parte3-etl-hop/
├── README.md
├── .env.example             # variáveis de conexão (modelo, sem senhas)
├── sql/
│   └── parte3_esquema_estrela.sql
├── docs/
│   └── parte3_guia_pipelines_hop.md
├── pipelines/               # arquivos .hpl
└── workflows/               # wf_carga.hwf
```

## Pré-requisitos

- Apache Hop instalado (Hop GUI).
- Instância PostgreSQL no AWS RDS com permissão de acesso (Security Group liberando a porta 5432 para o seu IP).
- Banco `universidade` da parte 1 e MongoDB da parte 2 acessíveis.
- Os CSVs em `data/ufs_csv/` (na raiz do repositório).

## Configuração

1. **Criar o banco do DW e o usuário do ETL.** Execute `sql/parte3_esquema_estrela.sql` em duas etapas
   (os comentários do arquivo indicam em qual banco rodar cada uma). Troque a senha do usuário `etl_hop`
   antes de executar.
2. **Variáveis.** Copie `.env.example` para `.env`, preencha os valores e cadastre as mesmas variáveis no ambiente
   do Hop (Project/Environment → Variables). As conexões e os caminhos dos pipelines usam `${DW_HOST}`,
   `${DW_PASSWORD}`, `${CSV_DIR}` etc., então nenhuma credencial fica nos arquivos versionados.
3. **Conexões no Hop (Metadata):**
   - `dw`: PostgreSQL, banco `dw_universidade`, usuário `etl_hop`.
   - `universidade`: PostgreSQL, banco com o schema `universidade` (parte 1).
   - `mongo`: MongoDB, banco `universidade_nosql` (parte 2).

## Execução

O workflow `workflows/wf_carga.hwf` roda os pipelines na ordem correta (as dimensões antes da fato):

```
pl_dim_departamento → pl_dim_semestre → pl_dim_disciplina → pl_dim_professor → pl_fato_turma
```

Também é possível executar cada pipeline isoladamente pelo Hop GUI (Run).

Antes de cada execução de teste, as tabelas do DW podem ser esvaziadas:

```sql
TRUNCATE dw.fato_turma, dw.dim_professor, dw.dim_disciplina, dw.dim_semestre, dw.dim_departamento RESTART IDENTITY CASCADE;
INSERT INTO dw.dim_departamento (codigo, nome) VALUES ('ND', 'NÃO INFORMADO');
```

## Regras de integração

- **Prioridade entre fontes** quando a mesma chave aparece em mais de uma: CSV > PostgreSQL > MongoDB.
- **Graduação:** `dim_disciplina` só recebe componentes com `nivel = 'G'`; turmas de outros níveis ficam fora da fato.
- **Turmas:** só entram turmas com `situacao_turma = 'CONSOLIDADA'`. O campo `docentes` é dividido, gerando uma linha por professor.
- **`codigo_turma`:** normalizado para o formato `TURMA 01` (nos bancos o valor é `T01`).
- **Professores** que aparecem apenas nas turmas (e não no cadastro de docentes) entram na dimensão sem jornada, formação e departamento.
- **Departamento `ND`:** usado quando a unidade referenciada não existe em `dim_departamento`.

Detalhes de cada transform, as consultas das fontes relacionais e a configuração do MongoDB Input estão em
[`docs/parte3_guia_pipelines_hop.md`](docs/parte3_guia_pipelines_hop.md).

## Validação

```sql
SELECT 'dim_departamento', COUNT(*) FROM dw.dim_departamento
UNION ALL SELECT 'dim_semestre',   COUNT(*) FROM dw.dim_semestre
UNION ALL SELECT 'dim_disciplina', COUNT(*) FROM dw.dim_disciplina
UNION ALL SELECT 'dim_professor',  COUNT(*) FROM dw.dim_professor
UNION ALL SELECT 'fato_turma',     COUNT(*) FROM dw.fato_turma;

SELECT fonte, COUNT(*) FROM dw.fato_turma GROUP BY fonte;
```

## Limitações conhecidas

- Como a granularidade é turma × professor, turmas com mais de um professor repetem `num_matriculados`; somar essa
  métrica por departamento ou semestre conta alunos mais de uma vez.
- `dim_professor` usa o nome como chave natural (o SIAPE vem mascarado nos CSVs), então a mesma pessoa com grafias
  diferentes entre as fontes pode gerar mais de uma linha.
- Os CSVs de turmas não trazem notas, então média, aprovados e reprovados só existem para as fontes relacionais.
