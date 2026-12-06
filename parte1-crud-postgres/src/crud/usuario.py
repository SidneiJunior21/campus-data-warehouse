from src.db import get_cursor


def criar(cpf, nome, data_nascimento=None, email=None, telefone=None, login=None, senha=None):
    sql = """
        INSERT INTO universidade.usuario (cpf, nome, data_nascimento, email, telefone, login, senha)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING cpf, nome, data_nascimento, email, telefone, login, senha;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf, nome, data_nascimento, email, telefone, login, senha))
        return dict(cur.fetchone())


def listar():
    sql = """
        SELECT cpf, nome, data_nascimento, email, telefone, login
        FROM universidade.usuario
        ORDER BY nome;
    """
    with get_cursor() as cur:
        cur.execute(sql)
        return [dict(row) for row in cur.fetchall()]


def buscar_por_cpf(cpf):
    sql = """
        SELECT cpf, nome, data_nascimento, email, telefone, login, senha
        FROM universidade.usuario
        WHERE cpf = %s;
    """
    with get_cursor() as cur:
        cur.execute(sql, (cpf,))
        row = cur.fetchone()
        return dict(row) if row else None


def atualizar(cpf, nome=None, data_nascimento=None, email=None, telefone=None, login=None, senha=None):
    campos = {
        "nome": nome,
        "data_nascimento": data_nascimento,
        "email": email,
        "telefone": telefone,
        "login": login,
        "senha": senha,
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
        RETURNING cpf, nome, data_nascimento, email, telefone, login, senha;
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
