> **Referência histórica:** este plano antecede a implementação CSV com staging. Para executar o pacote atual, consulte README.md e parte3_guia_pipelines_hop.md. As integrações das Partes 1 e 2 ainda não foram implementadas.

# Parte 3.2 – Guia dos pipelines no Apache Hop

## 0. Padrões que valem para todos os pipelines

**Conexões (Metadata → Relational Database Connection)**
- `dw` → RDS, database `dw_universidade`, usuário `etl_hop`.
- `universidade` → RDS, database onde está o schema `universidade` (parte 1), usuário com SELECT.

**Transform "CSV File Input"**: delimitador `,` · enclosure `"` · encoding `UTF-8` ·
header `Y` · todos os campos como `String` (converta depois; evita erro de parse).

**Truque de prioridade (usado em todas as dimensões).** Quando a mesma chave vem de
duas fontes (ex.: `DCOMP` no CSV e no Postgres), faça:

`Add constants (prioridade=1 para CSV, 2 para relacional)` → `Append streams` →
`Sort rows (chave ↑, prioridade ↑)` → `Unique rows (só pela chave)` → `Insert / Update`.

O *Unique rows* guarda a primeira linha de cada chave, então o CSV (dado oficial) vence
o banco de exemplo e o resultado é sempre o mesmo, sem depender de ordem de execução.

**Insert / Update**: Lookup key = chave de negócio, "Update field" = Y só nos atributos.
O `sk_*` é SERIAL: não coloque no mapeamento.

**Trim**: a coluna `sigla_academica` das unidades vem com espaços no final
(`"DCOMP     "`). Use *Select values → Meta-data* ou *String operations (trim both)* em todo
texto antes de comparar.

## 1. Ordem de execução (workflow `wf_carga.hwf`)

```
Start → pl_dim_departamento → pl_dim_semestre → pl_dim_disciplina
      → pl_dim_professor → pl_fato_turma → Success
```
Cada pipeline é uma ação *Pipeline*; ligue com hop de sucesso (verde). As dimensões
vêm antes porque a fato faz lookup nelas.

---

## 2. `pl_dim_departamento`

| Origem | Campos | Observação |
|---|---|---|
| `uni-csv-unidades-academicas-da-ufs.csv` | `sigla`→**codigo**, `nome`→**nome** | prioridade 1 |
| `com-csv-componentes-curriculares-da-ufs.csv` | `departamento` distinto → **codigo**, nome = o próprio código | prioridade 4; só para siglas que não existem em unidades (`CAA`, `UFS`) |
| Postgres `universidade.departamento` | `cod_depto`→**codigo**, `nome`→**nome** | prioridade 2 |
| MongoDB, coleção `departamento` | `cod_depto`→**codigo**, `nome`→**nome** | prioridade 3 (seção 7) |

SQL do *Table input* (conexão `universidade`):
```sql
SELECT cod_depto AS codigo, nome FROM universidade.departamento;
```
Os departamentos do seu `universidade.sql` são `DCOMP`, `DMA` e `DEST`. `DCOMP` e `DMA`
também existem no CSV de unidades, então o nome oficial (`DEPARTAMENTO DE COMPUTAÇÃO`,
em maiúsculas e com acento) prevalece sobre o do banco ("Departamento de Computacao").
`DEST` **não existe** nos CSVs (o de Estatística da UFS é `DECAT`), então fica só com a
versão do banco. Isso é esperado: a chave é o código.

Destino: `dw.dim_departamento` (Insert/Update por `codigo`, atualiza `nome`).

## 3. `pl_dim_semestre`

Fontes: `ano` + `periodo` das 7 turmas CSV (2020–2026) e do Postgres
(`SELECT DISTINCT ano, periodo FROM universidade.turma;`).
*Select values* (converter para Integer) → *Append streams* → *Unique rows* (ano, periodo)
→ *Table output* (ou Insert/Update por `ano, periodo`).

Para ler os 7 CSVs de uma vez, use **Text file input** com:
- File/directory = pasta dos CSVs
- Wildcard (RegExp) = `tur-csv-turmas-de-202[0-6]\.csv`

(O "CSV File Input" lê um arquivo só; o "Text file input" aceita wildcard.
Configure: separator `,`, enclosure `"`, header Y, encoding UTF-8.)

Valores esperados de `periodo` nos CSVs: 0, 1, 2, 3, 4 (o 0 são turmas anuais do
Colégio de Aplicação, que serão descartadas na fato; mantê-las na dimensão é inofensivo,
mas você pode filtrar `periodo IN (1,2,3,4)` se preferir).

## 4. `pl_dim_disciplina`

| Origem | Campos | Filtro |
|---|---|---|
| Componentes CSV | `codigo`, `nome`, `cr_total`, `departamento` | **`nivel = 'G'`** (graduação) — prioridade 1 |
| Postgres `universidade.disciplina` | `cod_disciplina`→codigo, `nome`, `cr_total`, `cod_depto`→departamento | prioridade 2 |

Por que filtrar `nivel = 'G'`: o CSV tem 33 mil linhas e o **mesmo código aparece em
níveis diferentes** (ex.: `ADM0002` existe como G e como L, com créditos diferentes).
Dentro de G não há códigos duplicados nos CSVs, então `codigo` fica único.

SQL do *Table input* (conexão `universidade`):
```sql
SELECT cod_disciplina AS codigo, nome, cr_total, cod_depto FROM universidade.disciplina;
```
Atenção: 3 dos 5 códigos do seu banco existem de verdade no CSV, **com outro nome**
(ex.: `COMP0409` é "Engenharia de Dados" no banco e "LINGUAGENS FORMAIS E COMPUTABILIDADE" no CSV;
`MAT0151` é "Cálculo I" no banco e "CÁLCULO A" no CSV). Pela regra de prioridade, o nome do CSV vence.
Explique isso na defesa (dado de teste vs. dado oficial). `EST0012` só existe no banco.
Filtrando aqui, a dimensão só tem graduação — e a fato herda esse filtro de graça (seção 6).

Depois do Unique rows:
1. *Database lookup* em `dw.dim_departamento` por `codigo = departamento` → retorna `sk_departamento`.
2. Se o lookup não achar (ex.: componentes do CSV cuja unidade não existe), caia no departamento `ND`:
   *If value is null* / valor padrão `'ND'` e repita o lookup.
3. *Insert / Update* em `dw.dim_disciplina` (key = `codigo`; update `nome`, `cr_total`, `sk_departamento`).

Converta `cr_total` para Integer antes de gravar.

## 5. `pl_dim_professor`

Três fontes, em **dois fluxos**:

**Fluxo A – cadastro de docentes** (prioridade 1 e 2)

- Docentes CSV (`doc-csv-docentes-da-ufs.csv`):
  `nome`→nome, `tipo_jornada_trabalho`→jornada_trabalho, `formacao`→formacao,
  `lotacao`→ departamento (veja abaixo).
- Postgres:
```sql
SELECT nome,
       CASE tipo_jornada WHEN 'DE'  THEN 'DEDICAÇÃO EXCLUSIVA'
                         WHEN '40h' THEN '40 HORAS SEMANAIS'
                         WHEN '20h' THEN '20 HORAS SEMANAIS' END AS jornada_trabalho,
       CASE formacao WHEN 'Graduacao'      THEN 'GRADUAÇÃO'
                     WHEN 'Especializacao' THEN 'ESPECIALIZAÇÃO'
                     ELSE UPPER(formacao) END                    AS formacao,
       cod_depto
FROM universidade.professor;
```
O mapeamento de jornada/formacao padroniza com o vocabulário do CSV
(`DEDICAÇÃO EXCLUSIVA`, `40 HORAS SEMANAIS`, `DOUTORADO`…). Na fato, use o **mesmo `nome`** (`pr.nome`), senão o lookup falha.

**Departamento do professor.** O CSV traz `lotacao` como **nome** da unidade
(`"DEPARTAMENTO DE HISTÓRIA"`), não sigla. Faça *Stream lookup* contra o CSV de unidades
(`nome` → `sigla`):
- Antes, no fluxo das unidades: *Sort rows* por `nome` + *Unique rows* por `nome`
  (há 20 nomes repetidos; ordene para que `tipo_academica = 'Departamento'` venha primeiro).
- Duas lotações do CSV de docentes não existem em unidades
  (`UNIDADE DE CLÍNICA CIRÚRGICA`, `UNIDADE MÉDICA DE SERVIÇOS HOSPITALARES`): cairão em `ND`.
- Depois, *Database lookup* em `dw.dim_departamento` por `codigo` → `sk_departamento`.

**Fluxo B – nomes que só aparecem nas turmas.** As turmas citam ~3.500 nomes e só
~1.790 estão no cadastro de docentes (o resto são professores substitutos, visitantes,
etc.). Se não entrarem na dimensão, as turmas deles somem da fato.
- Text file input (turmas) → *Split field to rows* (campo `docentes`, delimitador `, `) → *String operations* (trim)
  → *Unique rows* → *Insert / Update* com **"Update" desmarcado** (só insere se o nome não existir),
  `jornada_trabalho`/`formacao` NULL, `sk_departamento` NULL.
- **Execute o Fluxo B depois do A** (hop de espera: *Block this transform until transforms finish*, ou dois pipelines em sequência no workflow) para não sobrescrever dados melhores.

**Limitação dos dados de teste:** o seu banco tem o professor `Andre Britto`, e o CSV tem `ANDRE BRITTO DE CARVALHO`. Como a chave é o nome, viram **duas linhas** na dimensão (o nome do banco não tem acento/maiúsculas/sobrenome completos). Aplicar `UPPER` e remover acentos ajuda em alguns casos, mas não resolve esse; cite como limitação conhecida.

Chave: `nome` (único). O CSV de docentes não tem nomes repetidos, mas o nome é
frágil como chave natural; cite isso na apresentação como limitação (o SIAPE vem
mascarado, `308****`, então não serve).

## 6. `pl_fato_turma`

Granularidade: **1 linha por turma × professor**.

**Fluxo CSV** (`fonte = 'CSV'`):

1. *Text file input* com wildcard das 7 turmas (seção 3).
2. *Filter rows*: `situacao_turma = 'CONSOLIDADA'` (descarta ABERTA/CANCELADA/EXCLUIDA/INTERROMPIDA,
   que não têm resultado final) **e** `docentes IS NOT NULL` (168 linhas sem docente).
3. *Split field to rows*: campo `docentes`, delimitador `, `, novo campo `nome_professor`; depois trim.
4. *Select values*: converter `ano`, `periodo`, `matriculados` para Integer.
5. *Group by* (`codigo_componente`, `codigo_turma`, `ano`, `periodo`, `nome_professor`) somando `matriculados`
   — há 161 turmas repetidas na mesma chave (ex.: tipos distintos), e a UNIQUE da fato exigiria isso.
6. *Database lookup* (conexão `dw`):
   - `dim_disciplina` por `codigo = codigo_componente` → `sk_disciplina`, `sk_departamento`.
     **Marque "Do not pass the row if the lookup fails".** Isso descarta pós-graduação,
     residência, etc. (não estão na dimensão) e ~27 códigos sem componente.
   - `dim_semestre` por `ano`, `periodo` → `sk_semestre`.
   - `dim_professor` por `nome = nome_professor` → `sk_professor`.
7. *Add constants*: `fonte = 'CSV'`; `media_notas`, `num_aprovados`, `num_reprovados` = NULL
   (os CSVs não trazem notas — o enunciado diz "quando disponível").
8. *Table output* em `dw.fato_turma`, mapeando:
   `sk_professor, sk_disciplina, sk_departamento, sk_semestre, codigo_turma, fonte, num_matriculados(=matriculados), media_notas, num_aprovados, num_reprovados`.
   Para ficar idempotente, use *Insert / Update* com chave
   (`sk_professor, sk_disciplina, sk_semestre, codigo_turma`) no lugar do Table output.

Ordem de grandeza para conferir depois: ~83,5 mil combinações turma×professor antes dos filtros
de dimensão; o total gravado será menor (só graduação).

**Fluxo Postgres** (`fonte = 'POSTGRES'`) — aqui as notas existem (`cursa.nota`):
```sql
SELECT t.cod_disciplina                                        AS codigo_componente,
       'TURMA ' || LPAD(REGEXP_REPLACE(t.codigo_turma, '\D', '', 'g'), 2, '0') AS codigo_turma,
       t.ano, t.periodo,
       pr.nome                                                 AS nome_professor,
       COUNT(c.matricula)                                      AS matriculados,
       ROUND(AVG(c.nota)::numeric, 2)                          AS media_notas,
       COUNT(*) FILTER (WHERE c.nota >= 5)                     AS num_aprovados,
       COUNT(*) FILTER (WHERE c.nota <  5)                     AS num_reprovados
FROM universidade.turma t
JOIN universidade.leciona   l  ON l.id_turma = t.id_turma
JOIN universidade.professor pr ON pr.cpf = l.cpf_professor
LEFT JOIN universidade.cursa c ON c.id_turma = t.id_turma
GROUP BY t.cod_disciplina, t.codigo_turma, t.ano, t.periodo, pr.nome;
```
**Normalização do `codigo_turma`:** no seu banco é `T01`/`T02`; nos CSVs é `TURMA 01`. O `REGEXP_REPLACE`
+ `LPAD` converte `T01` → `TURMA 01` para a chave bater entre as fontes (faça o mesmo no fluxo Mongo).
Mesmos lookups do passo 6 (sem o filtro de graduação: as disciplinas do banco já estão na dimensão),
`fonte = 'POSTGRES'`. Aprovado = nota ≥ 5, reprovado = nota < 5, como no enunciado.
A query lê direto das tabelas, então pega também as linhas inseridas depois pelo CRUD da parte 1.

**O que esperar dos 3 dados de exemplo do banco:** só turmas com professor em `leciona` entram
(2 de 3; `COMP0455 T01` não tem professor, e a fato exige um). A turma `COMP0409 2026/1` terá
matriculados = 2, média = 7,85, aprovados = 2, reprovados = 0.

## 7. Fonte MongoDB (parte 2)

Pelo seu código (`init_mongo.py`), o modelo é **normalizado, uma coleção por tabela**
(sem documentos embutidos), com `$jsonSchema`. Isso facilita: cada coleção vira um
*MongoDB Input* simples e os joins são feitos no Hop.

**Conexão:** Metadata → MongoDB Connection (mesma `MONGO_URI` do `.env`), database `universidade_nosql`.

**MongoDB Input** (um por coleção): *Query expression* `{}`, e na aba *Fields* declare cada
campo com *Path* = nome do campo (ex.: `cod_depto`), tipo String/Integer/Number.

| Pipeline | Coleção → campos lidos | Vira |
|---|---|---|
| `pl_dim_departamento` | `departamento`: `cod_depto`, `nome` | `codigo`, `nome` (prioridade 3) |
| `pl_dim_semestre` | `turma`: `ano`, `periodo` | `ano`, `periodo` |
| `pl_dim_disciplina` | `disciplina`: `cod_disciplina`, `nome`, `cr_total`, `cod_depto` | `codigo`, `nome`, `cr_total`, departamento (prioridade 3) |
| `pl_dim_professor` | `professor`: `nome`, `tipo_jornada`, `formacao`, `cod_depto` | veja mapeamento abaixo |
| `pl_fato_turma` | `turma` + `leciona` + `professor` + `cursa` | veja abaixo |

**Mapeamento de valores do Mongo para o vocabulário do CSV** (*Value mapper*):
- `tipo_jornada`: `DE` → `DEDICAÇÃO EXCLUSIVA`, `40h` → `40 HORAS SEMANAIS`, `20h` → `20 HORAS SEMANAIS`.
- `formacao`: o schema guarda sem acento (`Graduacao`, `Especializacao`) → `GRADUAÇÃO`, `ESPECIALIZAÇÃO`; `Mestrado`/`Doutorado` → só `UPPER`.

**Fato a partir do Mongo** (`fonte = 'MONGODB'`). Não há `$lookup`/join no Mongo Input, então:
1. `turma` → `id_turma_pg`, `cod_disciplina`, `ano`, `periodo`, `codigo_turma`.
2. `leciona` → `cpf_professor`, `id_turma_pg`.
3. `professor` → `cpf`, `nome`.
4. `cursa` → `id_turma_pg`, `nota`. Faça *Group by* `id_turma_pg` para obter:
   `matriculados` = contagem, `media_notas` = média de `nota`, `num_aprovados` = nº de `nota >= 5`
   (crie antes um campo 0/1 com *Formula*/*Calculator* e some), `num_reprovados` = nº de `nota < 5`.
   Notas nulas não entram em média/aprovados/reprovados.
5. *Stream lookup*/*Merge join*: `turma` ⟵ `leciona` (por `id_turma_pg`) ⟵ `professor` (`cpf_professor = cpf`) ⟵ agregado de `cursa` (por `id_turma_pg`).
   Turma sem linha em `cursa` fica com `matriculados = 0` e médias NULL.
6. Daí em diante é igual ao fluxo do Postgres: lookups nas 3 dimensões + Insert/Update.

**Cuidados específicos:**
- `vagas` (campo da turma no Mongo) **não é** `matriculados`; não use como métrica.
- O `codigo_turma` no Mongo é o mesmo do Postgres (`T01`). Normalize para `TURMA 01` com *Formula* no Hop
  (`'TURMA ' + lpad(replace(codigo_turma,'T',''), 2, '0')`), igual ao `REGEXP_REPLACE` da query do Postgres.
- `periodo` no schema só aceita 1 a 4 (inteiro) e `ano` é inteiro: converta direto, sem parse de texto.

**Sobre a "duplicação" Postgres × Mongo:** o seu `migrate_from_postgres.py` copia as 10 tabelas para o Mongo,
e o CRUD da parte 2 só altera `usuario`, `estudante`, `vinculo` e `curso`, que **não entram no esquema estrela**.
Ou seja, turma/leciona/cursa/professor/disciplina/departamento no Mongo são cópia do Postgres (mais o que
alguém tenha inserido direto no Mongo). Não é problema: a chave `UNIQUE` da fato e o Insert/Update tornam a carga idempotente.
Para o fluxo Mongo da fato, deixe **"Update" desmarcado** no Insert/Update, assim, o que já veio do Postgres
(com notas) não é sobrescrito, e só entram linhas realmente novas do Mongo.

## 8. Conferência para a apresentação

Rode no DBeaver/psql, no banco `dw_universidade`, depois do workflow:
```sql
SELECT 'dim_departamento', COUNT(*) FROM dw.dim_departamento
UNION ALL SELECT 'dim_semestre',   COUNT(*) FROM dw.dim_semestre
UNION ALL SELECT 'dim_disciplina', COUNT(*) FROM dw.dim_disciplina
UNION ALL SELECT 'dim_professor',  COUNT(*) FROM dw.dim_professor
UNION ALL SELECT 'fato_turma',     COUNT(*) FROM dw.fato_turma;

-- por fonte (prova que as fontes foram integradas)
SELECT fonte, COUNT(*) FROM dw.fato_turma GROUP BY fonte;

-- exemplo analítico
SELECT s.ano, s.periodo, d.codigo, p.nome, f.num_matriculados, f.media_notas
FROM dw.fato_turma f
JOIN dw.dim_semestre   s ON s.sk_semestre   = f.sk_semestre
JOIN dw.dim_disciplina d ON d.sk_disciplina = f.sk_disciplina
JOIN dw.dim_professor  p ON p.sk_professor  = f.sk_professor
WHERE d.codigo = 'COMP0409'
ORDER BY s.ano, s.periodo;
```
Antes de apresentar, deixe as tabelas **vazias** (`TRUNCATE dw.fato_turma, dw.dim_professor,
dw.dim_disciplina, dw.dim_semestre, dw.dim_departamento RESTART IDENTITY CASCADE;`)
e reinsira a linha `ND` do final do script SQL.

## 9. Pontos de atenção para a defesa

- **Dupla contagem:** como a fato é turma × professor, turmas com 2+ professores repetem `num_matriculados`; somar matriculados por departamento infla o total. Explique isso (ou conte turmas distintas).
- **Sem notas nos CSVs:** média/aprovados/reprovados só existem para a fonte relacional (via `cursa`).
- **Filtro de graduação:** vem de `nivel = 'G'` em Componentes; turmas cujo componente não existe no CSV (~27 códigos) ficam de fora.
- **Colisão de códigos entre fontes** (`COMP0212`, `DCOMP`…): resolvida pela prioridade CSV > relacional > Mongo.
- Teste cada pipeline isoladamente (botão *Run*, olhando o *Preview* de cada transform) antes de montar o workflow.
