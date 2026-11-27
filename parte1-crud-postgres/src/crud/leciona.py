from src.db import get_cursor


def criar(cpf_professor, id_turma):
    sql = """
        INSERT INTO universidade.leciona (cpf_professor, id_turma)
        VALUES (%s, %s)
        RETURNING cpf_professor, id_turma;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf_professor, id_turma))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT l.cpf_professor, p.nome AS professor, l.id_turma,
               t.cod_disciplina, d.nome AS disciplina, t.ano, t.periodo, t.codigo_turma
        FROM universidade.leciona l
        JOIN universidade.professor p ON p.cpf = l.cpf_professor
        JOIN universidade.turma t ON t.id_turma = l.id_turma
        JOIN universidade.disciplina d ON d.cod_disciplina = t.cod_disciplina
        ORDER BY t.ano DESC, t.periodo DESC, p.nome;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_professor(cpf_professor):
    sql = """
        SELECT l.cpf_professor, l.id_turma, t.cod_disciplina, t.ano, t.periodo, t.codigo_turma
        FROM universidade.leciona l
        JOIN universidade.turma t ON t.id_turma = l.id_turma
        WHERE l.cpf_professor = %s
        ORDER BY t.ano DESC, t.periodo DESC;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf_professor,))
        return [dict(row) for row in cur.fetchall()]


def buscar_por_turma(id_turma):
    sql = """
        SELECT l.cpf_professor, p.nome AS professor, l.id_turma
        FROM universidade.leciona l
        JOIN universidade.professor p ON p.cpf = l.cpf_professor
        WHERE l.id_turma = %s
        ORDER BY p.nome;
    """
    with get_cursor() as cur:
        cur.execute(sql, (id_turma,))
        return [dict(row) for row in cur.fetchall()]


def atualizar(cpf_professor, id_turma_atual, novo_cpf_professor=None, novo_id_turma=None):
    cpf_destino = novo_cpf_professor or cpf_professor
    turma_destino = novo_id_turma if novo_id_turma is not None else id_turma_atual
    sql = """
        UPDATE universidade.leciona
        SET cpf_professor = %s, id_turma = %s
        WHERE cpf_professor = %s AND id_turma = %s
        RETURNING cpf_professor, id_turma;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf_destino, turma_destino, cpf_professor, id_turma_atual))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(cpf_professor, id_turma):
    sql = "DELETE FROM universidade.leciona WHERE cpf_professor = %s AND id_turma = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (cpf_professor, id_turma))
        return cur.rowcount > 0
