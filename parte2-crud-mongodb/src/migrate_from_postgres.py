from datetime import date, datetime
from decimal import Decimal

from src.db import get_pg_cursor, mongo_session
from src.init_mongo import aplicar_esquema_e_indices


def _normalizar_valor(valor):
    if isinstance(valor, (date, datetime)):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, Decimal):
        return float(valor)
    return valor


def _normalizar_linha(row):
    return {k: _normalizar_valor(v) for k, v in dict(row).items()}


MIGRATION_SPECS = [
    ("usuario", "SELECT cpf, nome, email, data_nascimento, telefone, endereco FROM universidade.usuario;", ("cpf",)),
    ("departamento", "SELECT cod_depto, nome, orcamento FROM universidade.departamento;", ("cod_depto",)),
    ("curso", "SELECT cod_curso, nome, cod_depto, carga_horaria FROM universidade.curso;", ("cod_curso",)),
    (
        "professor",
        "SELECT cpf, nome, tipo_jornada, formacao, salario, cod_depto FROM universidade.professor;",
        ("cpf",),
    ),
    ("estudante", "SELECT matricula, cpf, ano_ingresso FROM universidade.estudante;", ("matricula",)),
    (
        "vinculo",
        "SELECT id_vinculo AS id_vinculo_pg, matricula, cod_curso, data_inicio, data_fim, status FROM universidade.vinculo;",
        ("matricula", "cod_curso", "data_inicio"),
    ),
    (
        "disciplina",
        "SELECT cod_disciplina, nome, cod_depto, cr_total FROM universidade.disciplina;",
        ("cod_disciplina",),
    ),
    (
        "turma",
        "SELECT id_turma AS id_turma_pg, cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas FROM universidade.turma;",
        ("cod_disciplina", "ano", "periodo", "codigo_turma"),
    ),
    ("leciona", "SELECT cpf_professor, id_turma AS id_turma_pg FROM universidade.leciona;", ("cpf_professor", "id_turma_pg")),
    ("cursa", "SELECT matricula, id_turma AS id_turma_pg, nota FROM universidade.cursa;", ("matricula", "id_turma_pg")),
]


def migrar_dados(pg_cur, mongo_db):
    """Migra todas as tabelas de `universidade` (PostgreSQL) para colecoes no MongoDB."""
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
