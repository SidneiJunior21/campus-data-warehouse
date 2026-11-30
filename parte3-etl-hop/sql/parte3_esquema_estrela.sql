-- =====================================================================
-- PARTE 3.1 - ESQUEMA ESTRELA (turmas de graduação) - PostgreSQL / RDS
-- =====================================================================
-- Ordem de execução:
--   PASSO 1 (conectado no banco "postgres" como usuário master do RDS)
--   PASSO 2 (conectado no banco novo "dw_universidade", ainda como master)
-- =====================================================================


-- ---------------------------------------------------------------------
-- PASSO 1: database + usuário do ETL
-- ---------------------------------------------------------------------
CREATE DATABASE dw_universidade;

-- Troque a senha antes de rodar!
CREATE USER etl_hop WITH PASSWORD 'TROQUE_ESTA_SENHA';

REVOKE ALL ON DATABASE dw_universidade FROM PUBLIC;
GRANT CONNECT ON DATABASE dw_universidade TO etl_hop;


-- ---------------------------------------------------------------------
-- PASSO 2: conecte em dw_universidade (\c dw_universidade) e rode o resto
-- ---------------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS dw;

-- ============================ DIMENSÕES ==============================

-- Departamento / Unidade: código (sigla) e nome
CREATE TABLE dw.dim_departamento (
    sk_departamento  SERIAL       PRIMARY KEY,
    codigo           VARCHAR(30)  NOT NULL,
    nome             VARCHAR(250) NOT NULL,
    CONSTRAINT uq_dim_departamento_codigo UNIQUE (codigo)
);

-- Semestre: ano e período
CREATE TABLE dw.dim_semestre (
    sk_semestre  SERIAL   PRIMARY KEY,
    ano          SMALLINT NOT NULL CHECK (ano BETWEEN 1990 AND 2100),
    periodo      SMALLINT NOT NULL CHECK (periodo BETWEEN 0 AND 4),
    CONSTRAINT uq_dim_semestre UNIQUE (ano, periodo)
);

-- Disciplina (componente curricular): código, nome, departamento, créditos
CREATE TABLE dw.dim_disciplina (
    sk_disciplina    SERIAL       PRIMARY KEY,
    codigo           VARCHAR(30)  NOT NULL,
    nome             VARCHAR(300) NOT NULL,
    cr_total         SMALLINT     CHECK (cr_total IS NULL OR cr_total >= 0),
    sk_departamento  INTEGER      REFERENCES dw.dim_departamento (sk_departamento),
    CONSTRAINT uq_dim_disciplina_codigo UNIQUE (codigo)
);

-- Professor: nome, jornada de trabalho, formação, departamento de lotação
CREATE TABLE dw.dim_professor (
    sk_professor      SERIAL       PRIMARY KEY,
    nome              VARCHAR(250) NOT NULL,
    jornada_trabalho  VARCHAR(100),
    formacao          VARCHAR(100),
    sk_departamento   INTEGER      REFERENCES dw.dim_departamento (sk_departamento),
    CONSTRAINT uq_dim_professor_nome UNIQUE (nome)
);

-- ============================== FATO =================================
-- Granularidade: 1 linha por (turma x professor).
-- Médias/aprovados/reprovados ficam NULL quando não disponíveis.
CREATE TABLE dw.fato_turma (
    sk_fato_turma     BIGSERIAL    PRIMARY KEY,
    sk_professor      INTEGER      NOT NULL REFERENCES dw.dim_professor    (sk_professor),
    sk_disciplina     INTEGER      NOT NULL REFERENCES dw.dim_disciplina   (sk_disciplina),
    sk_departamento   INTEGER      NOT NULL REFERENCES dw.dim_departamento (sk_departamento),
    sk_semestre       INTEGER      NOT NULL REFERENCES dw.dim_semestre     (sk_semestre),
    codigo_turma      VARCHAR(30)  NOT NULL,           -- ex.: 'TURMA 01'
    fonte             VARCHAR(20)  NOT NULL,           -- 'CSV', 'POSTGRES' ou 'MONGODB'
    num_matriculados  INTEGER      NOT NULL CHECK (num_matriculados >= 0),
    media_notas       NUMERIC(4,2) CHECK (media_notas IS NULL OR media_notas BETWEEN 0 AND 10),
    num_aprovados     INTEGER      CHECK (num_aprovados  IS NULL OR num_aprovados  >= 0),
    num_reprovados    INTEGER      CHECK (num_reprovados IS NULL OR num_reprovados >= 0),
    CONSTRAINT uq_fato_turma UNIQUE (sk_professor, sk_disciplina, sk_semestre, codigo_turma)
);

CREATE INDEX ix_fato_turma_semestre     ON dw.fato_turma (sk_semestre);
CREATE INDEX ix_fato_turma_disciplina   ON dw.fato_turma (sk_disciplina);
CREATE INDEX ix_fato_turma_departamento ON dw.fato_turma (sk_departamento);

-- ============== PERMISSÕES DO USUÁRIO USADO PELAS ROTINAS ============
GRANT USAGE ON SCHEMA dw TO etl_hop;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA dw TO etl_hop;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA dw TO etl_hop;

ALTER DEFAULT PRIVILEGES IN SCHEMA dw
    GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON TABLES TO etl_hop;
ALTER DEFAULT PRIVILEGES IN SCHEMA dw
    GRANT USAGE, SELECT ON SEQUENCES TO etl_hop;

ALTER ROLE etl_hop SET search_path = dw, public;

-- Lembrete: no Security Group do RDS, libere a porta 5432 para o IP
-- do computador onde o Apache Hop vai rodar no dia da avaliação.

-- ---------------------------------------------------------------------
-- Linha "coringa" ('ND'): usada quando um componente curricular ou a lotação
-- de um docente aponta para uma unidade que não existe em dim_departamento.
-- Rode como master e ANTES do ETL (o ETL não apaga esta linha).
-- ---------------------------------------------------------------------
INSERT INTO dw.dim_departamento (codigo, nome)
VALUES ('ND', 'NÃO INFORMADO')
ON CONFLICT (codigo) DO NOTHING;
