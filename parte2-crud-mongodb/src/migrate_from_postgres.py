from datetime import date, datetime
from decimal import Decimal

from src.db import get_pg_cursor, mongo_session
from src.init_mongo import aplicar_esquema_e_indices


def _normalizar_valor(valor):
    if isinstance(valor, (date, datetime)):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, Decimal):
        if valor == int(valor):
            return int(valor)
        return float(valor)
    return valor


def _normalizar_linha(row):
    return {k: _normalizar_valor(v) for k, v in dict(row).items()}


MIGRATION_SPECS = [
    ("usuario", "SELECT cpf, nome, data_nascimento, email, telefone, login, senha FROM universidade.usuario;", ("cpf",)),
    ("departamento", "SELECT cod_depto, nome, chefe, orcamento, comissal FROM universidade.departamento;", ("cod_depto",)),
    (
        "professor",
        "SELECT mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario FROM universidade.professor;",
        ("mat_professor",),
    ),
    ("curso", "SELECT idCurso AS idcurso, nome, grau, turno, campus, nivel FROM universidade.curso;", ("idcurso",)),
    ("estudante", "SELECT mat_estudante, cpf, MC AS mc, ano_ingresso FROM universidade.estudante;", ("mat_estudante",)),
    (
        "vinculo",
        "SELECT idVinculo AS idvinculo, mat_estudante, curso, data_entrada, status, data_saida FROM universidade.vinculo;",
        ("idvinculo",),
    ),
    ("projeto", "SELECT id_projeto, descricao FROM universidade.projeto;", ("id_projeto",)),
    ("plano", "SELECT id_projeto, mat_professor, mat_estudante, ano FROM universidade.plano;", ("mat_estudante", "ano")),
    ("disciplina", "SELECT cod_disc, nome, pre_req, creditos, depto_responsavel FROM universidade.disciplina;", ("cod_disc",)),
    ("semestre", "SELECT ano, semestre, data_inicio, data_fom FROM universidade.semestre;", ("ano", "semestre")),
    ("sala", "SELECT id_sala, descricao FROM universidade.sala;", ("id_sala",)),
    ("horario", "SELECT id_horario, dia, slot FROM universidade.horario;", ("id_horario",)),
    ("turma", "SELECT id_turma, cod_disc, numero, ano, semestre FROM universidade.turma;", ("id_turma",)),
    ("leciona", "SELECT id_turma, mat_professor FROM universidade.leciona;", ("id_turma", "mat_professor")),
    ("alocacao", "SELECT id_turma, id_horario, id_sala FROM universidade.alocacao;", ("id_turma", "id_horario")),
    ("cursa", "SELECT mat_estudante, id_turma, nota FROM universidade.cursa;", ("mat_estudante", "id_turma")),
]


def migrar_dados(pg_cur, mongo_db):
    aplicar_esquema_e_indices(mongo_db)
    resumo = {}

    for colecao, sql, key_fields in MIGRATION_SPECS:
        pg_cur.execute(sql)
        rows = pg_cur.fetchall()
        migrados = 0
        for row in rows:
            doc = _normalizar_linha(row)
            filtro = {k: doc[k] for k in key_fields}
            mongo_db[colecao].replace_one(filtro, doc, upsert=True)
            migrados += 1
        resumo[colecao] = migrados

    return resumo


def executar_migracao():
    with get_pg_cursor() as pg_cur, mongo_session() as mongo_db:
        resumo = migrar_dados(pg_cur, mongo_db)
        print("Migracao PostgreSQL -> MongoDB concluida:")
        for colecao, qtd in resumo.items():
            print(f"  - {colecao}: {qtd} documento(s)")
        return resumo


if __name__ == "__main__":
    executar_migracao()
