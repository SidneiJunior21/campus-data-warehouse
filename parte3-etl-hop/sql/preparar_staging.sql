CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.turmas_2020 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2021 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2022 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2023 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2024 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2025 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.turmas_2026 (componente_curricular text, codigo_componente text, codigo_turma text, campus_turma text, local text, ano text, periodo text, data_inicio text, data_fim text, docentes text, descricao_horario text, total_solicitacoes text, capacidade_aluno text, matriculados text, tipo text, data_consolidacao text, situacao_turma text, modalidade_educacao text);
CREATE TABLE IF NOT EXISTS stg.unidades (id_unidade text, nome text, sigla text, sigla_academica text, id_unidade_responsavel text, unidade_responsavel text, id_unidade_gestora text, unidade_gestora text, id_gestora_academica text, unidade_gestora_academica text, tipo_organizacional text, tipo_academica text);
CREATE TABLE IF NOT EXISTS stg.componentes (id_componente text, nivel text, tipo_componente text, codigo text, nome text, departamento text, codigo_antigo text, ch_total text, cr_total text, ch_aula text, ch_laboratorio text, ch_estagio text, ch_dedicada_docente text, ch_ead text, equivalencia text, pre_requisito text, co_requisito text, ementa text, bibliografia text, curso text, ativo text, num_unidades text, tem_orientador text, aceita_subturma text, permite_horario_flexivel text, permite_horario_docente_flexivel text, conteudo_variavel text, eminentemente_pratica text);
CREATE TABLE IF NOT EXISTS stg.docentes (siape text, nome text, tipo_jornada_trabalho text, formacao text, vinculo text, categoria text, classe_funcional text, lotacao text, data_admissao text);

CREATE OR REPLACE VIEW stg.turmas AS
SELECT * FROM stg.turmas_2020
UNION ALL SELECT * FROM stg.turmas_2021
UNION ALL SELECT * FROM stg.turmas_2022
UNION ALL SELECT * FROM stg.turmas_2023
UNION ALL SELECT * FROM stg.turmas_2024
UNION ALL SELECT * FROM stg.turmas_2025
UNION ALL SELECT * FROM stg.turmas_2026;

CREATE TABLE IF NOT EXISTS stg.pg_departamento (cod_depto text, nome text);
CREATE TABLE IF NOT EXISTS stg.pg_disciplina (cod_disc text, nome text, creditos smallint, depto_responsavel text);
CREATE TABLE IF NOT EXISTS stg.pg_professor (mat_professor text, nome text, tipo_jornada_trabalho text, formacao text, departamento text);
CREATE TABLE IF NOT EXISTS stg.pg_turma (id_turma integer, cod_disc text, numero integer, ano smallint, semestre smallint);
CREATE TABLE IF NOT EXISTS stg.pg_leciona (id_turma integer, mat_professor text);
CREATE TABLE IF NOT EXISTS stg.pg_cursa (mat_estudante text, id_turma integer, nota double precision);

CREATE TABLE IF NOT EXISTS stg.mongo_departamento (cod_depto text, nome text);
CREATE TABLE IF NOT EXISTS stg.mongo_disciplina (cod_disc text, nome text, creditos smallint, depto_responsavel text);
CREATE TABLE IF NOT EXISTS stg.mongo_usuario (cpf bigint, nome text);
CREATE TABLE IF NOT EXISTS stg.mongo_professor (mat_professor text, cpf bigint, departamento text, formacao text, tipo_jornada_trabalho text);
CREATE TABLE IF NOT EXISTS stg.mongo_turma (id_turma integer, cod_disc text, numero integer, ano smallint, semestre smallint);
CREATE TABLE IF NOT EXISTS stg.mongo_leciona (id_turma integer, mat_professor text);
CREATE TABLE IF NOT EXISTS stg.mongo_cursa (mat_estudante text, id_turma integer, nota double precision);

GRANT USAGE ON SCHEMA stg TO etl_hop;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA stg TO etl_hop;
ALTER DEFAULT PRIVILEGES IN SCHEMA stg GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON TABLES TO etl_hop;
