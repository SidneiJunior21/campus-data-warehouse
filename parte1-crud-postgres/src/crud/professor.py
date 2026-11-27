from src.db import get_cursor


def criar(cpf, nome, tipo_jornada, formacao, salario, cod_depto):
    sql = """
        INSERT INTO universidade.professor (cpf, nome, tipo_jornada, formacao, salario, cod_depto)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING cpf, nome, tipo_jornada, formacao, salario, cod_depto;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf, nome, tipo_jornada, formacao, salario, cod_depto))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT p.cpf, p.nome, p.tipo_jornada, p.formacao, p.salario, p.cod_depto, d.nome AS departamento
        FROM universidade.professor p
        JOIN universidade.departamento d ON d.cod_depto = p.cod_depto
        ORDER BY p.nome;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_cpf(cpf):
    sql = """
        SELECT cpf, nome, tipo_jornada, formacao, salario, cod_depto
        FROM universidade.professor
        WHERE cpf = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(cpf, nome=None, tipo_jornada=None, formacao=None, salario=None, cod_depto=None):
    campos = {
        "nome": nome,
        "tipo_jornada": tipo_jornada,
        "formacao": formacao,
        "salario": salario,
        "cod_depto": cod_depto,
    }
    sets = []
    valores = []
    for coluna, valor in campos.items():
        if valor is not None:
            sets.append(f"{coluna} = %s")
            valores.append(valor)

    if not sets:
        return buscar_por_cpf(cpf)

    valores.append(cpf)
    sql = f"""
        UPDATE universidade.professor
        SET {", ".join(sets)}
        WHERE cpf = %s
        RETURNING cpf, nome, tipo_jornada, formacao, salario, cod_depto;
    """
    with get_cursor() as cur:
        cur.execute(sql, tuple(valores))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(cpf):
    sql = "DELETE FROM universidade.professor WHERE cpf = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (cpf,))
        return cur.rowcount > 0
