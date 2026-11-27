from contextlib import contextmanager
from pathlib import Path

import pytest

from src import db
from src.crud import leciona, professor, turma, usuario


class FakeCursor:
    def __init__(self, fetchone_result=None, fetchall_result=None, rowcount=1):
        self.fetchone_result = fetchone_result
        self.fetchall_result = fetchall_result or []
        self.rowcount = rowcount
        self.queries = []

    def execute(self, sql, params=None):
        self.queries.append((sql, params))

    def fetchone(self):
        return self.fetchone_result

    def fetchall(self):
        return self.fetchall_result

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self, cursor_factory=None):
        return self._cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


def _patch_cursor(monkeypatch, module, fake_cur):
    @contextmanager
    def _fake_get_cursor(dict_cursor=True):
        yield fake_cur

    monkeypatch.setattr(module, "get_cursor", _fake_get_cursor)


def test_get_cursor_commit_e_close(monkeypatch):
    cur = FakeCursor()
    conn = FakeConnection(cur)
    monkeypatch.setattr(db, "get_connection", lambda: conn)

    with db.get_cursor() as c:
        c.execute("SELECT 1;")

    assert conn.committed is True
    assert conn.rolled_back is False
    assert conn.closed is True


def test_get_cursor_rollback_em_erro(monkeypatch):
    cur = FakeCursor()
    conn = FakeConnection(cur)
    monkeypatch.setattr(db, "get_connection", lambda: conn)

    with pytest.raises(RuntimeError):
        with db.get_cursor():
            raise RuntimeError("falha simulada")

    assert conn.committed is False
    assert conn.rolled_back is True
    assert conn.closed is True


def test_crud_usuario(monkeypatch):
    registro = {
        "cpf": "99999999900",
        "nome": "Joao Silva",
        "email": "joao@ufs.br",
        "data_nascimento": "1990-01-15",
        "telefone": "79999990000",
        "endereco": "Aracaju",
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, usuario, cur)

    criado = usuario.criar("99999999900", "Joao Silva", "joao@ufs.br", "1990-01-15", "79999990000", "Aracaju")
    assert criado["cpf"] == "99999999900"
    assert "INSERT INTO universidade.usuario" in cur.queries[-1][0]

    lista = usuario.listar()
    assert len(lista) == 1
    assert "SELECT cpf" in cur.queries[-1][0]

    encontrado = usuario.buscar_por_cpf("99999999900")
    assert encontrado["email"] == "joao@ufs.br"

    atualizado = usuario.atualizar("99999999900", nome="Joao Atualizado")
    assert atualizado is not None
    assert "UPDATE universidade.usuario" in cur.queries[-1][0]
    assert cur.queries[-1][1] == ("Joao Atualizado", "99999999900")

    assert usuario.deletar("99999999900") is True
    assert "DELETE FROM universidade.usuario" in cur.queries[-1][0]


def test_crud_professor(monkeypatch):
    registro = {
        "cpf": "11111111100",
        "nome": "Andre Britto",
        "tipo_jornada": "DE",
        "formacao": "Doutorado",
        "salario": 14500.0,
        "cod_depto": "DCOMP",
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, professor, cur)

    criado = professor.criar("11111111100", "Andre Britto", "DE", "Doutorado", 14500.0, "DCOMP")
    assert criado["cod_depto"] == "DCOMP"
    assert "INSERT INTO universidade.professor" in cur.queries[-1][0]

    assert len(professor.listar()) == 1
    assert professor.buscar_por_cpf("11111111100")["formacao"] == "Doutorado"

    professor.atualizar("11111111100", salario=15000.0)
    assert cur.queries[-1][1] == (15000.0, "11111111100")

    assert professor.deletar("11111111100") is True


def test_crud_turma(monkeypatch):
    registro = {
        "id_turma": 1,
        "cod_disciplina": "COMP0409",
        "ano": 2026,
        "periodo": 1,
        "codigo_turma": "T01",
        "horario": "24T34",
        "local": "Didatica VI",
        "vagas": 40,
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, turma, cur)

    criada = turma.criar("COMP0409", 2026, 1, "T01", 40, "24T34", "Didatica VI")
    assert criada["id_turma"] == 1
    assert "INSERT INTO universidade.turma" in cur.queries[-1][0]

    assert len(turma.listar()) == 1
    assert turma.buscar_por_id(1)["codigo_turma"] == "T01"

    turma.atualizar(1, vagas=45)
    assert cur.queries[-1][1] == (45, 1)

    assert turma.deletar(1) is True


def test_crud_leciona(monkeypatch):
    registro = {"cpf_professor": "11111111100", "id_turma": 1}
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, leciona, cur)

    criado = leciona.criar("11111111100", 1)
    assert criado == registro
    assert "INSERT INTO universidade.leciona" in cur.queries[-1][0]

    assert len(leciona.listar()) == 1
    assert len(leciona.buscar_por_professor("11111111100")) == 1
    assert len(leciona.buscar_por_turma(1)) == 1

    leciona.atualizar("11111111100", 1, novo_id_turma=2)
    assert cur.queries[-1][1] == ("11111111100", 2, "11111111100", 1)

    assert leciona.deletar("11111111100", 1) is True


def test_script_universidade_contem_todas_tabelas():
    sql_path = Path(__file__).resolve().parents[2] / "docs" / "universidade.sql"
    conteudo = sql_path.read_text(encoding="utf-8")
    tabelas = [
        "usuario",
        "departamento",
        "curso",
        "professor",
        "estudante",
        "vinculo",
        "disciplina",
        "turma",
        "leciona",
        "cursa",
    ]
    for tabela in tabelas:
        assert f"CREATE TABLE IF NOT EXISTS {tabela}" in conteudo
