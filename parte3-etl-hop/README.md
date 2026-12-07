# Parte 3 — Integração de dados com Apache Hop

## Estrutura

- `data/ufs_csv/`: dez CSVs originais (2020–2026 para turmas).
- `pipeline/`: seis pipelines de extração, transformação e carga.
- `workflows/wf_carga_dw.hwf`: execução sequencial das seis pipelines.
- `metadata/`: conexão `dw` e configurações locais de execução.
- `project-config.json`: configuração do projeto Hop.
- `sql/`: criação do esquema estrela, staging e validação.
- `docs/parte3_guia_pipelines_hop.md`: funcionamento e integração pendente.
- `docs/planejamento_original.md`: referência histórica, não instruções da versão atual.

## Como executar em outro computador

1. Instale Java, Apache Hop (versão testada: 2.20.0) e PostgreSQL. Extraia o ZIP.
2. Em uma instalação nova, crie o banco `dw_universidade` como administrador (no pgAdmin, Databases > Create > Database). No arquivo `sql/parte3_esquema_estrela.sql`, execute separadamente a criação do usuário `etl_hop` com uma senha própria e os comandos REVOKE/GRANT do passo 1, no banco `postgres`. Não execute novamente CREATE DATABASE se já criou o banco pela interface. Conecte-se a `dw_universidade` e execute somente o passo 2. Não recrie tabelas se já existem.
3. No banco `dw_universidade`, como administrador, execute `sql/preparar_staging.sql`.
4. No Hop, registre/abra um projeto apontando para a pasta extraída `parte3-etl-hop`, usando `project-config.json`. A pasta de metadados deve ser `${PROJECT_HOME}/metadata`. Se necessário, crie as configurações de execução locais de pipeline e workflow com nome `local`.
5. Abra Metadata > Relational Database Connections > `dw`. Confira host `localhost`, porta `5432`, banco `dw_universidade` e usuário `etl_hop`. A senha foi substituída por `${DW_PASSWORD}`: defina essa variável no ambiente do Hop ou substitua o campo pela sua senha apenas na sua cópia local. Teste a conexão. O arquivo `.env.example` é apenas referência; não é carregado automaticamente. Não compartilhe credenciais.
6. Abra `workflows/wf_carga_dw.hwf` e execute com a configuração `local`. Os CSVs são encontrados por caminhos relativos a `${PROJECT_HOME}`.
7. Execute `sql/validacao.sql` no pgAdmin e compare as contagens abaixo.

## Modelo e resultados observados

| Tabela | Chave de negócio | Registros após teste |
|---|---|---:|
| dim_departamento | codigo | 235 |
| dim_semestre | ano, periodo | 35 |
| dim_disciplina | codigo | 13.002 |
| dim_professor | nome | 3.565 |
| fato_turma | professor, disciplina, semestre, codigo_turma | 84.441 |
| Total | | 101.278 |

Foram carregados 103.029 registros brutos em dez tabelas de staging. `stg.turmas` é uma visão que reúne os sete anos. O workflow foi executado sem erros em 2,919 s no ambiente de teste; as contagens do DW permaneceram iguais após reexecução. Isso não comprova igualdade integral dos valores.

A fato possui uma linha por turma × professor. Não some matriculados indiscriminadamente entre professores: uma turma com vários docentes pode repetir a métrica. Os CSVs não fornecem notas, aprovados ou reprovados; esses campos permanecem NULL. A carga atual não deve ser reexecutada sobre um DW já enriquecido pelas outras fontes sem ajustar as regras de atualização (ver guia).