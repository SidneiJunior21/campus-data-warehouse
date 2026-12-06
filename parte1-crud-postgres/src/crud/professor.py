from src.db import get_cursor


def criar(
    mat_professor,
    cpf=None,
    departamento=None,
    formacao=None,
    data_admissao=None,
    tipo_jornada_trabalho=None,
    salario=None,
):
    sql = """
        INSERT INTO universidade.professor
            (mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario;
    """
    with get_cursor() as cur:
        cur.execute(
            sql,
            (mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario),
        )
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT p.mat_professor, p.cpf, u.nome, p.departamento, p.formacao,
               p.data_admissao, p.tipo_jornada_trabalho, p.salario
        FROM universidade.professor p
        LEFT JOIN universidade.usuario u ON u.cpf = p.cpf
        ORDER BY p.mat_professor;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_matricula(mat_professor):
    sql = """
        SELECT p.mat_professor, p.cpf, u.nome, p.departamento, p.formacao,
               p.data_admissao, p.tipo_jornada_trabalho, p.salario
        FROM universidade.professor p
        LEFT JOIN universidade.usuario u ON u.cpf = p.cpf
        WHERE p.mat_professor = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (mat_professor,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(
    mat_professor,
    cpf=None,
    departamento=None,
    formacao=None,
    data_admissao=None,
    tipo_jornada_trabalho=None,
    salario=None,
):
    campos = {
        "cpf": cpf,
        "departamento": departamento,
        "formacao": formacao,
        "data_admissao": data_admissao,
        "tipo_jornada_trabalho": tipo_jornada_trabalho,
        "salario": salario,
    }
    sets = []
    valores = []
    for coluna, valor in campos.items():
        if valor is not None:
            sets.append(f"{coluna} = %s")
            valores.append(valor)

    if not sets:
        return buscar_por_matricula(mat_professor)

    valores.append(mat_professor)
    sql = f"""
        UPDATE universidade.professor
        SET {", ".join(sets)}
        WHERE mat_professor = %s
        RETURNING mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario;
    """
    with get_cursor() as cur:
        cur.execute(sql, tuple(valores))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(mat_professor):
    sql = "DELETE FROM universidade.professor WHERE mat_professor = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (mat_professor,))
        return cur.rowcount > 0
