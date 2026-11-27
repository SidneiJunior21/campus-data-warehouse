from src.db import get_cursor


def criar(cpf, nome, email, data_nascimento, telefone=None, endereco=None):
    sql = """
        INSERT INTO universidade.usuario (cpf, nome, email, data_nascimento, telefone, endereco)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING cpf, nome, email, data_nascimento, telefone, endereco;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf, nome, email, data_nascimento, telefone, endereco))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT cpf, nome, email, data_nascimento, telefone, endereco
        FROM universidade.usuario
        ORDER BY nome;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_cpf(cpf):
    sql = """
        SELECT cpf, nome, email, data_nascimento, telefone, endereco
        FROM universidade.usuario
        WHERE cpf = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(cpf, nome=None, email=None, data_nascimento=None, telefone=None, endereco=None):
    campos = {
        "nome": nome,
        "email": email,
        "data_nascimento": data_nascimento,
        "telefone": telefone,
        "endereco": endereco,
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
        UPDATE universidade.usuario
        SET {", ".join(sets)}
        WHERE cpf = %s
        RETURNING cpf, nome, email, data_nascimento, telefone, endereco;
    """
    with get_cursor() as cur:
        cur.execute(sql, tuple(valores))
        row = cur.fetchone()
        return dict(row) if row else None


def deletar(cpf):
    sql = "DELETE FROM universidade.usuario WHERE cpf = %s;"
    with get_cursor() as cur:
        cur.execute(sql, (cpf,))
        return cur.rowcount > 0
