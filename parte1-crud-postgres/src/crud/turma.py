from src.db import get_cursor


def criar(cod_disc, numero=None, ano=None, semestre=None):
    sql = """
        INSERT INTO universidade.turma (cod_disc, numero, ano, semestre)
        VALUES (%s, %s, %s, %s)
        RETURNING id_turma, cod_disc, numero, ano, semestre;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cod_disc, numero, ano, semestre))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT t.id_turma, t.cod_disc, d.nome AS disciplina, t.numero, t.ano, t.semestre
        FROM universidade.turma t
        LEFT JOIN universidade.disciplina d ON d.cod_disc = t.cod_disc
        ORDER BY t.id_turma;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_id(id_turma):
    sql = """
        SELECT id_turma, cod_disc, numero, ano, semestre
        FROM universidade.turma
        WHERE id_turma = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (id_turma,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(id_turma, cod_disc=None, numero=None, ano=None, semestre=None):
    campos = {
        "cod_disc": cod_disc,
        "numero": numero,
        "ano": ano,
        "semestre": semestre,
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
        RETURNING id_turma, cod_disc, numero, ano, semestre;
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
