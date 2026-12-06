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
        "cpf": 99999999900,
        "nome": "Joao Silva",
        "data_nascimento": "1990-01-15",
        "email": ["joao@ufs.br"],
        "telefone": ["79999990000"],
        "login": "joao",
        "senha": "123",
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, usuario, cur)

    criado = usuario.criar(99999999900, "Joao Silva", "1990-01-15", ["joao@ufs.br"], ["79999990000"], "joao", "123")
    assert criado["cpf"] == 99999999900
    assert "INSERT INTO universidade.usuario" in cur.queries[-1][0]

    assert len(usuario.listar()) == 1
    assert usuario.buscar_por_cpf(99999999900)["login"] == "joao"

    atualizado = usuario.atualizar(99999999900, nome="Joao Atualizado")
    assert atualizado is not None
    assert cur.queries[-1][1] == ("Joao Atualizado", 99999999900)

    assert usuario.deletar(99999999900) is True


def test_crud_professor(monkeypatch):
    registro = {
        "mat_professor": "P1600",
        "cpf": 11111111100,
        "departamento": "DCOMP",
        "formacao": "Doutorado",
        "data_admissao": "2020-03-01",
        "tipo_jornada_trabalho": "DE",
        "salario": 6000.0,
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, professor, cur)

    criado = professor.criar("P1600", 11111111100, "DCOMP", "Doutorado", "2020-03-01", "DE", 6000.0)
    assert criado["mat_professor"] == "P1600"
    assert "INSERT INTO universidade.professor" in cur.queries[-1][0]

    assert len(professor.listar()) == 1
    assert professor.buscar_por_matricula("P1600")["departamento"] == "DCOMP"

    professor.atualizar("P1600", salario=6500.0)
    assert cur.queries[-1][1] == (6500.0, "P1600")

    assert professor.deletar("P1600") is True


def test_crud_turma(monkeypatch):
    registro = {
        "id_turma": 28,
        "cod_disc": "COMP0311",
        "numero": 2,
        "ano": 2019,
        "semestre": 1,
    }
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, turma, cur)

    criada = turma.criar("COMP0311", 2, 2019, 1)
    assert criada["id_turma"] == 28
    assert "INSERT INTO universidade.turma" in cur.queries[-1][0]

    assert len(turma.listar()) == 1
    assert turma.buscar_por_id(28)["cod_disc"] == "COMP0311"

    turma.atualizar(28, numero=3)
    assert cur.queries[-1][1] == (3, 28)

    assert turma.deletar(28) is True


def test_crud_leciona(monkeypatch):
    registro = {"id_turma": 28, "mat_professor": "P100"}
    cur = FakeCursor(fetchone_result=registro, fetchall_result=[registro], rowcount=1)
    _patch_cursor(monkeypatch, leciona, cur)

    criado = leciona.criar(28, "P100")
    assert criado == registro
    assert "INSERT INTO universidade.leciona" in cur.queries[-1][0]

    assert len(leciona.listar()) == 1
    assert len(leciona.buscar_por_professor("P100")) == 1
    assert len(leciona.buscar_por_turma(28)) == 1

    leciona.atualizar(28, "P100", nova_mat_professor="P200")
    assert cur.queries[-1][1] == (28, "P200", 28, "P100")

    assert leciona.deletar(28, "P100") is True


def test_script_universidade_contem_todas_tabelas():
    sql_path = Path(__file__).resolve().parents[2] / "docs" / "universidade.sql"
    conteudo = sql_path.read_text(encoding="utf-8")
    tabelas = [
        "universidade.usuario",
        "universidade.professor",
        "universidade.departamento",
        "universidade.curso",
        "universidade.estudante",
        "universidade.vinculo",
        "universidade.projeto",
        "universidade.plano",
        "universidade.disciplina",
        "universidade.semestre",
        "universidade.sala",
        "universidade.horario",
        "universidade.turma",
        "universidade.leciona",
        "universidade.alocacao",
        "universidade.cursa",
    ]
    for tabela in tabelas:
        assert f"CREATE TABLE {tabela}" in conteudo
