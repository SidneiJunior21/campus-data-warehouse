CREATE SCHEMA IF NOT EXISTS universidade;

SET search_path TO universidade;

CREATE TABLE IF NOT EXISTS usuario (
    cpf VARCHAR(11) PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    data_nascimento DATE NOT NULL,
    telefone VARCHAR(20),
    endereco VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS departamento (
    cod_depto VARCHAR(10) PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    orcamento NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (orcamento >= 0)
);

CREATE TABLE IF NOT EXISTS curso (
    cod_curso VARCHAR(10) PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cod_depto VARCHAR(10) NOT NULL REFERENCES departamento(cod_depto),
    carga_horaria INTEGER NOT NULL CHECK (carga_horaria > 0)
);

CREATE TABLE IF NOT EXISTS professor (
    cpf VARCHAR(11) PRIMARY KEY REFERENCES usuario(cpf) ON DELETE CASCADE,
    nome VARCHAR(120) NOT NULL,
    tipo_jornada VARCHAR(30) NOT NULL CHECK (tipo_jornada IN ('20h', '40h', 'DE')),
    formacao VARCHAR(40) NOT NULL CHECK (formacao IN ('Graduacao', 'Especializacao', 'Mestrado', 'Doutorado')),
    salario NUMERIC(10, 2) NOT NULL CHECK (salario > 0),
    cod_depto VARCHAR(10) NOT NULL REFERENCES departamento(cod_depto)
);

CREATE TABLE IF NOT EXISTS estudante (
    matricula VARCHAR(15) PRIMARY KEY,
    cpf VARCHAR(11) NOT NULL UNIQUE REFERENCES usuario(cpf) ON DELETE CASCADE,
    ano_ingresso INTEGER NOT NULL CHECK (ano_ingresso >= 1960)
);

CREATE TABLE IF NOT EXISTS vinculo (
    id_vinculo SERIAL PRIMARY KEY,
    matricula VARCHAR(15) NOT NULL REFERENCES estudante(matricula) ON DELETE CASCADE,
    cod_curso VARCHAR(10) NOT NULL REFERENCES curso(cod_curso),
    data_inicio DATE NOT NULL,
    data_fim DATE,
    status VARCHAR(20) NOT NULL CHECK (status IN ('ATIVO', 'TRANCADO', 'CONCLUIDO', 'CANCELADO'))
);

CREATE TABLE IF NOT EXISTS disciplina (
    cod_disciplina VARCHAR(15) PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cod_depto VARCHAR(10) NOT NULL REFERENCES departamento(cod_depto),
    cr_total INTEGER NOT NULL CHECK (cr_total > 0)
);

CREATE TABLE IF NOT EXISTS turma (
    id_turma SERIAL PRIMARY KEY,
    cod_disciplina VARCHAR(15) NOT NULL REFERENCES disciplina(cod_disciplina),
    ano INTEGER NOT NULL CHECK (ano >= 2000),
    periodo INTEGER NOT NULL CHECK (periodo IN (1, 2, 3, 4)),
    codigo_turma VARCHAR(10) NOT NULL,
    horario VARCHAR(40),
    local VARCHAR(60),
    vagas INTEGER NOT NULL CHECK (vagas > 0),
    UNIQUE (cod_disciplina, ano, periodo, codigo_turma)
);

CREATE TABLE IF NOT EXISTS leciona (
    cpf_professor VARCHAR(11) NOT NULL REFERENCES professor(cpf) ON DELETE CASCADE,
    id_turma INTEGER NOT NULL REFERENCES turma(id_turma) ON DELETE CASCADE,
    PRIMARY KEY (cpf_professor, id_turma)
);

CREATE TABLE IF NOT EXISTS cursa (
    matricula VARCHAR(15) NOT NULL REFERENCES estudante(matricula) ON DELETE CASCADE,
    id_turma INTEGER NOT NULL REFERENCES turma(id_turma) ON DELETE CASCADE,
    nota NUMERIC(4, 2) CHECK (nota >= 0 AND nota <= 10),
    PRIMARY KEY (matricula, id_turma)
);

INSERT INTO departamento (cod_depto, nome, orcamento) VALUES
    ('DCOMP', 'Departamento de Computacao', 150000.00),
    ('DMA', 'Departamento de Matematica', 110000.00),
    ('DEST', 'Departamento de Estatistica', 95000.00)
ON CONFLICT (cod_depto) DO NOTHING;

INSERT INTO curso (cod_curso, nome, cod_depto, carga_horaria) VALUES
    ('CC', 'Ciencia da Computacao', 'DCOMP', 3200),
    ('EC', 'Engenharia de Computacao', 'DCOMP', 3600),
    ('SI', 'Sistemas de Informacao', 'DCOMP', 3000),
    ('MAT', 'Matematica', 'DMA', 2800)
ON CONFLICT (cod_curso) DO NOTHING;

INSERT INTO disciplina (cod_disciplina, nome, cod_depto, cr_total) VALUES
    ('COMP0409', 'Engenharia de Dados', 'DCOMP', 4),
    ('COMP0455', 'Banco de Dados I', 'DCOMP', 4),
    ('COMP0393', 'Programacao Imperativa', 'DCOMP', 4),
    ('MAT0151', 'Calculo I', 'DMA', 4),
    ('EST0012', 'Probabilidade e Estatistica', 'DEST', 4)
ON CONFLICT (cod_disciplina) DO NOTHING;

INSERT INTO usuario (cpf, nome, email, data_nascimento, telefone, endereco) VALUES
    ('11111111100', 'Andre Britto', 'andre.britto@ufs.br', '1982-05-14', '79999001100', 'Av. Marechal Rondon, Sao Cristovao'),
    ('22222222200', 'Carla Mendes', 'carla.mendes@ufs.br', '1985-09-21', '79999002200', 'Rua Lagarto, Aracaju'),
    ('33333333300', 'Lucas Ferreira', 'lucas.ferreira@academico.ufs.br', '2002-03-10', '79999003300', 'Av. Beira Mar, Aracaju'),
    ('44444444400', 'Mariana Costa', 'mariana.costa@academico.ufs.br', '2003-11-02', '79999004400', 'Rua Itabaiana, Aracaju')
ON CONFLICT (cpf) DO NOTHING;

INSERT INTO professor (cpf, nome, tipo_jornada, formacao, salario, cod_depto) VALUES
    ('11111111100', 'Andre Britto', 'DE', 'Doutorado', 14500.00, 'DCOMP'),
    ('22222222200', 'Carla Mendes', '40h', 'Doutorado', 11200.00, 'DMA')
ON CONFLICT (cpf) DO NOTHING;

INSERT INTO estudante (matricula, cpf, ano_ingresso) VALUES
    ('20220001001', '33333333300', 2022),
    ('20230002002', '44444444400', 2023)
ON CONFLICT (matricula) DO NOTHING;

INSERT INTO vinculo (matricula, cod_curso, data_inicio, data_fim, status) VALUES
    ('20220001001', 'CC', '2022-05-01', NULL, 'ATIVO'),
    ('20230002002', 'SI', '2023-05-01', NULL, 'ATIVO');

INSERT INTO turma (cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas) VALUES
    ('COMP0409', 2026, 1, 'T01', '24T34', 'Didatica VI - Sala 102', 40),
    ('COMP0455', 2026, 1, 'T01', '35M34', 'Didatica VI - Lab 01', 35),
    ('MAT0151', 2026, 1, 'T02', '24M12', 'Didatica V - Sala 204', 50)
ON CONFLICT (cod_disciplina, ano, periodo, codigo_turma) DO NOTHING;

INSERT INTO leciona (cpf_professor, id_turma)
SELECT '11111111100', id_turma FROM turma WHERE cod_disciplina = 'COMP0409' AND ano = 2026 AND periodo = 1 AND codigo_turma = 'T01'
ON CONFLICT DO NOTHING;

INSERT INTO leciona (cpf_professor, id_turma)
SELECT '22222222200', id_turma FROM turma WHERE cod_disciplina = 'MAT0151' AND ano = 2026 AND periodo = 1 AND codigo_turma = 'T02'
ON CONFLICT DO NOTHING;

INSERT INTO cursa (matricula, id_turma, nota)
SELECT '20220001001', id_turma, 8.50 FROM turma WHERE cod_disciplina = 'COMP0409' AND ano = 2026 AND periodo = 1 AND codigo_turma = 'T01'
ON CONFLICT DO NOTHING;

INSERT INTO cursa (matricula, id_turma, nota)
SELECT '20230002002', id_turma, 7.20 FROM turma WHERE cod_disciplina = 'COMP0409' AND ano = 2026 AND periodo = 1 AND codigo_turma = 'T01'
ON CONFLICT DO NOTHING;
