from src.db import get_cursor


def criar(id_turma, mat_professor):
    sql = """
        INSERT INTO universidade.leciona (id_turma, mat_professor)
        VALUES (%s, %s)
        RETURNING id_turma, mat_professor;
    """
    with get_cursor() as cur:
        cur.execute(sql, (id_turma, mat_professor))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT l.id_turma, l.mat_professor, u.nome AS professor,
               t.cod_disc, d.nome AS disciplina, t.numero, t.ano, t.semestre
        FROM universidade.leciona l
        JOIN universidade.professor p ON p.mat_professor = l.mat_professor
        LEFT JOIN universidade.usuario u ON u.cpf = p.cpf
        JOIN universidade.turma t ON t.id_turma = l.id_turma
        LEFT JOIN universidade.disciplina d ON d.cod_disc = t.cod_disc
        ORDER BY l.id_turma, l.mat_professor;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_professor(mat_professor):
    sql = """
        SELECT l.id_turma, l.mat_professor, t.cod_disc, t.numero, t.ano, t.semestre
        FROM universidade.leciona l
        JOIN universidade.turma t ON t.id_turma = l.id_turma
        WHERE l.mat_professor = %s
        ORDER BY t.ano DESC, t.semestre DESC, l.id_turma;
    """
    with get_cursor() as cur:
        cur.execute(sql, (mat_professor,))
        return [dict(row) for row in cur.fetchall()]


def buscar_por_turma(id_turma):
    sql = """
        SELECT l.id_turma, l.mat_professor, u.nome AS professor
        FROM universidade.leciona l
        JOIN universidade.professor p ON p.mat_professor = l.mat_professor
        LEFT JOIN universidade.usuario u ON u.cpf = p.cpf
        WHERE l.id_turma = %s
        ORDER BY l.mat_professor;
    """
    with get_cursor() as cur:
        cur.execute(sql, (id_turma,))
        return [dict(row) for row in cur.fetchall()]


def atualizar(id_turma_atual, mat_professor_atual, novo_id_turma=None, nova_mat_professor=None):
    turma_destino = novo_id_turma if novo_id_turma is not None else id_turma_atual
    prof_destino = nova_mat_professor or mat_professor_atual
    sql = """
        UPDATE universidade.leciona
        SET id_turma = %s, mat_professor = %s
        WHERE id_turma = %s AND mat_professor = %s
        RETURNING id_turma, mat_professor;
    """
    with get_cursor() as cur:
        cur.execute(sql, (turma_destino, prof_destino, id_turma_atual, mat_professor_atual))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(id_turma, mat_professor):
    sql = "DELETE FROM universidade.leciona WHERE id_turma = %s AND mat_professor = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (id_turma, mat_professor))
        return cur.rowcount > 0
