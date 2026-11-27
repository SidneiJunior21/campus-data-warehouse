from src.db import get_cursor


def criar(cod_disciplina, ano, periodo, codigo_turma, vagas, horario=None, local=None):
    sql = """
        INSERT INTO universidade.turma (cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id_turma, cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT t.id_turma, t.cod_disciplina, d.nome AS disciplina, t.ano, t.periodo,
               t.codigo_turma, t.horario, t.local, t.vagas
        FROM universidade.turma t
        JOIN universidade.disciplina d ON d.cod_disciplina = t.cod_disciplina
        ORDER BY t.ano DESC, t.periodo DESC, t.cod_disciplina, t.codigo_turma;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_id(id_turma):
    sql = """
        SELECT id_turma, cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas
        FROM universidade.turma
        WHERE id_turma = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (id_turma,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(id_turma, cod_disciplina=None, ano=None, periodo=None, codigo_turma=None, horario=None, local=None, vagas=None):
    campos = {
        "cod_disciplina": cod_disciplina,
        "ano": ano,
        "periodo": periodo,
        "codigo_turma": codigo_turma,
        "horario": horario,
        "local": local,
        "vagas": vagas,
    }
    sets = []
    valores = []
    for coluna, valor in campos.items():
        if valor is not None:
            sets.append(f"{coluna} = %s")
            valores.append(valor)

    if not sets:
        return buscar_por_id(id_turma)

    valores.append(id_turma)
    sql = f"""
        UPDATE universidade.turma
        SET {", ".join(sets)}
        WHERE id_turma = %s
        RETURNING id_turma, cod_disciplina, ano, periodo, codigo_turma, horario, local, vagas;
    """
    with get_cursor() as cur:
        cur.execute(sql, tuple(valores))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(id_turma):
    sql = "DELETE FROM universidade.turma WHERE id_turma = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (id_turma,))
        return cur.rowcount > 0
