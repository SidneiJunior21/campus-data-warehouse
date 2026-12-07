# Guia da implementação atual e continuidade

## Fluxo implementado

O workflow executa, em sequência, as seguintes pipelines. A extração usa CSV Input e Table Output; as demais pipelines usam Table Input com SQL de carga e uma transformação Dummy de conclusão. A consulta retorna uma linha com a quantidade afetada, portanto I=1 no log não significa apenas um registro carregado.

| Pipeline | Operação |
|---|---|
| pl_stage_csv | Lê os dez CSVs e recarrega as tabelas stg (truncate). |
| pl_dim_departamento | Prioriza siglas das unidades, complementa com códigos dos componentes e mantém ND. |
| pl_dim_semestre | Seleciona pares distintos de ano e período (0–4). |
| pl_dim_disciplina | Filtra nível G, deduplica por código e associa departamento ou ND. |
| pl_dim_professor | Prioriza cadastro de docentes, associa lotação pelo nome da unidade e complementa com nomes das turmas. |
| pl_fato_turma | Filtra turmas consolidadas, separa docentes por vírgula, relaciona dimensões, agrupa por chave e soma matriculados. |

## Continuidade: PostgreSQL e MongoDB (não implementados)

1. Configure conexões de leitura para os bancos reais das Partes 1 e 2, sem publicar senhas. Confira os esquemas e coleções com os responsáveis antes de criar consultas.
2. Extraia departamentos, disciplinas, professores, turmas, vínculos de docência e matrículas/notas para staging separada por fonte. O planejamento original contém sugestões de consultas e mapeamentos que precisam ser conferidos com os bancos reais.
3. Harmonize códigos, nomes, períodos e códigos de turma (por exemplo T01 versus TURMA 01). Verifique colisões entre códigos e divergências de nomes; não presuma identidade apenas por nomes semelhantes.
4. Integre dimensões respeitando a prioridade planejada CSV > PostgreSQL > MongoDB, mas permita completar atributos ausentes quando a correspondência for confirmada. Evite duplicar registros migrados do PostgreSQL para MongoDB.
5. Calcule média de notas, aprovados (nota >= 5) e reprovados (nota < 5) a partir das matrículas com notas válidas. Não substitua valores desconhecidos por zero. Confirme a granularidade e a regra de prioridade para métricas de fontes diferentes.
6. Ajuste as operações ON CONFLICT antes de executar a carga integrada: atualmente pl_fato_turma sobrescreve notas com NULL e fonte com CSV; pl_dim_professor pode sobrescrever atributos com NULL ou ND. As demais dimensões também atualizam atributos. Defina regras de preservação e rastreabilidade por fonte; não execute o workflow CSV isolado sobre o DW enriquecido até resolver isso.
7. Acrescente as pipelines ao workflow integrado na ordem staging, dimensões, fato e validação. Teste em um banco separado antes de usar o DW do grupo.

## Validação e limitações

Confira contagens por fonte e ano, chaves duplicadas, referências às dimensões, registros descartados e métricas antes/depois da reexecução. O script de validação atual foi criado para a carga exclusivamente CSV; adapte a verificação de notas ao cenário integrado. O teste realizado confirmou contagens estáveis, não igualdade completa dos dados. A chave de professor por nome pode gerar duplicidade cadastral; a chave de turma não inclui campus e pode agrupar turmas com códigos coincidentes. A soma de matriculados por professor pode contar a mesma turma mais de uma vez.

O arquivo planejamento_original.md preserva o plano anterior como referência histórica. A arquitetura efetivamente implementada usa staging e SQL, não todas as transformações gráficas descritas naquele plano.
