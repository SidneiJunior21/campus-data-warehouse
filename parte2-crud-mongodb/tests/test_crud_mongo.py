from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from bson import ObjectId

from src.crud import curso, estudante, usuario, vinculo
from src.init_mongo import COLLECTION_SCHEMAS, UNIQUE_INDEXES, aplicar_esquema_e_indices
from src.migrate_from_postgres import MIGRATION_SPECS, migrar_dados, migrar_de_sql


class FakeCursorResult:
    def __init__(self, docs):
        self._docs = list(docs)

    def sort(self, field, direction):
        reverse = direction < 0
        self._docs.sort(key=lambda d: (d.get(field) is None, d.get(field)), reverse=reverse)
        return self

    def __iter__(self):
        return iter(self._docs)


class FakeCollection:
    def __init__(self):
        self.docs = []
        self.indexes = []

    def _matches(self, doc, filtro):
        for k, v in filtro.items():
            if isinstance(v, dict) and "$in" in v:
                if doc.get(k) not in v["$in"]:
                    return False
            elif doc.get(k) != v:
                return False
        return True

    def create_index(self, keys, **opts):
        self.indexes.append((keys, opts))

    def insert_one(self, doc):
        novo = dict(doc)
        novo.setdefault("_id", ObjectId())
        self.docs.append(novo)
        return SimpleNamespace(inserted_id=novo["_id"])

    def replace_one(self, filtro, doc, upsert=False):
        for i, existing in enumerate(self.docs):
            if self._matches(existing, filtro):
                novo = dict(doc)
                novo["_id"] = existing["_id"]
                self.docs[i] = novo
                return
        if upsert:
            self.insert_one(doc)

    def find_one(self, filtro=None, projection=None):
        filtro = filtro or {}
        for d in self.docs:
            if self._matches(d, filtro):
                return dict(d)
        return None

    def find(self, filtro=None, projection=None):
        filtro = filtro or {}
        return FakeCursorResult([dict(d) for d in self.docs if self._matches(d, filtro)])

    def count_documents(self, filtro):
        return sum(1 for d in self.docs if self._matches(d, filtro))

    def find_one_and_update(self, filtro, update, return_document=None):
        for d in self.docs:
            if self._matches(d, filtro):
                d.update(update.get("$set", {}))
                return dict(d)
        return None

    def update_many(self, filtro, update):
        count = 0
        for d in self.docs:
            if self._matches(d, filtro):
                d.update(update.get("$set", {}))
                count += 1
        return SimpleNamespace(modified_count=count)

    def delete_one(self, filtro):
        for i, d in enumerate(self.docs):
            if self._matches(d, filtro):
                self.docs.pop(i)
                return SimpleNamespace(deleted_count=1)
        return SimpleNamespace(deleted_count=0)

    def delete_many(self, filtro):
        antes = len(self.docs)
        self.docs = [d for d in self.docs if not self._matches(d, filtro)]
        return SimpleNamespace(deleted_count=antes - len(self.docs))


class FakeMongoDB:
    def __init__(self):
        self.name = "fake_universidade"
        self._collections = {name: FakeCollection() for name in COLLECTION_SCHEMAS}
        self.created_validators = {}

    def __getattr__(self, name):
        if name in self._collections:
            return self._collections[name]
        raise AttributeError(name)

    def __getitem__(self, name):
        return self._collections[name]

    def list_collection_names(self):
        return list(self.created_validators.keys())

    def create_collection(self, name, **kwargs):
        self.created_validators[name] = kwargs

    def command(self, cmd):
        if "collMod" in cmd:
            self.created_validators[cmd["collMod"]] = cmd


class FakePgCursor:
    def __init__(self, rows_by_table):
        self.rows_by_table = rows_by_table
        self._current_rows = []

    def execute(self, sql):
        for table, rows in self.rows_by_table.items():
            if f"universidade.{table}" in sql:
                self._current_rows = rows
                return
        self._current_rows = []

    def fetchall(self):
        return self._current_rows


def test_esquema_cobre_todas_as_16_tabelas():
    esperadas = {
        "usuario",
        "departamento",
        "professor",
        "curso",
        "estudante",
        "vinculo",
        "projeto",
        "plano",
        "disciplina",
        "semestre",
        "sala",
        "horario",
        "turma",
        "leciona",
        "alocacao",
        "cursa",
    }
    assert set(COLLECTION_SCHEMAS.keys()) == esperadas
    assert set(UNIQUE_INDEXES.keys()) == esperadas
    assert {spec[0] for spec in MIGRATION_SPECS} == esperadas


def test_aplicar_esquema_e_indices():
    db = FakeMongoDB()
    aplicar_esquema_e_indices(db)
    assert len(db.created_validators) == 16
    assert any(opts.get("unique") for _, opts in db.usuario.indexes)
    assert any(opts.get("unique") for _, opts in db.estudante.indexes)
    assert any(opts.get("unique") for _, opts in db.curso.indexes)
    assert any(opts.get("unique") for _, opts in db.vinculo.indexes)
    login_idx = next(opts for _, opts in db.usuario.indexes if opts.get("name") == "uq_usuario_login")
    assert "sparse" not in login_idx
    assert login_idx["partialFilterExpression"] == {"login": {"$type": "string"}}
    est_cpf_idx = next(opts for _, opts in db.estudante.indexes if opts.get("name") == "uq_estudante_cpf")
    assert "sparse" not in est_cpf_idx
    assert est_cpf_idx["partialFilterExpression"] == {"cpf": {"$type": "number"}}


def test_migracao_postgres_para_mongodb_idempotente():
    db = FakeMongoDB()
    pg_cur = FakePgCursor(
        {
            "usuario": [
                {
                    "cpf": Decimal("22222222201"),
                    "nome": "Steve Jobs",
                    "data_nascimento": date(1990, 3, 5),
                    "email": ["steve@email.com", "steve@apple.com"],
                    "telefone": None,
                    "login": "steve",
                    "senha": "s1",
                }
            ],
            "departamento": [
                {
                    "cod_depto": "DCOMP",
                    "nome": "Departamento de Computação",
                    "chefe": "P100",
                    "orcamento": Decimal("10000.00"),
                    "comissal": 1000.0,
                }
            ],
            "curso": [
                {
                    "idcurso": 1,
                    "nome": "Ciência da Computação",
                    "grau": "Bacharelado",
                    "turno": "Vespertino",
                    "campus": "São Cristóvão",
                    "nivel": "Graduação",
                }
            ],
            "estudante": [
                {
                    "mat_estudante": "E101",
                    "cpf": Decimal("22222222201"),
                    "mc": Decimal("7.5"),
                    "ano_ingresso": 2021,
                }
            ],
            "vinculo": [
                {
                    "idvinculo": 1,
                    "mat_estudante": "E101",
                    "curso": 1,
                    "data_entrada": None,
                    "status": "Ativo",
                    "data_saida": None,
                }
            ],
        }
    )

    resumo1 = migrar_dados(pg_cur, db)
    resumo2 = migrar_dados(pg_cur, db)

    assert resumo1["usuario"] == 1
    assert resumo2["usuario"] == 1
    assert db.usuario.count_documents({}) == 1
    doc_usuario = db.usuario.find_one({"cpf": 22222222201})
    assert doc_usuario["data_nascimento"] == "1990-03-05"
    assert isinstance(doc_usuario["cpf"], int)
    assert doc_usuario["email"] == ["steve@email.com", "steve@apple.com"]
    assert db.estudante.find_one({"mat_estudante": "E101"})["mc"] == 7.5


def test_crud_usuario_e_set_null():
    db = FakeMongoDB()
    criado = usuario.criar(
        22222222201, "Steve Jobs", "1990-03-05", ["steve@email.com"], None, "steve", "s1", db=db
    )
    assert criado["cpf"] == 22222222201

    atualizado = usuario.atualizar(22222222201, nome="Steve P. Jobs", db=db)
    assert atualizado["nome"] == "Steve P. Jobs"

    estudante.criar("E101", 22222222201, 7.0, 2021, db=db)
    assert usuario.deletar(22222222201, db=db) is True
    assert estudante.buscar_por_matricula("E101", db=db)["cpf"] is None


def test_integridade_referencial_estudante_curso_vinculo():
    db = FakeMongoDB()

    with pytest.raises(ValueError, match="usuario"):
        estudante.criar("E101", 99999999999, 7.0, 2021, db=db)

    usuario.criar(22222222201, "Steve Jobs", "1990-03-05", db=db)
    estudante.criar("E101", 22222222201, 7.0, 2021, db=db)
    c = curso.criar("Ciência da Computação", "Vespertino", "Bacharelado", "São Cristóvão", "Graduação", db=db)
    assert c["idcurso"] == 1

    with pytest.raises(ValueError, match="estudante"):
        vinculo.criar("E999", 1, "2021-05-01", "Ativo", db=db)

    with pytest.raises(ValueError, match="curso"):
        vinculo.criar("E101", 999, "2021-05-01", "Ativo", db=db)

    v = vinculo.criar("E101", 1, "2021-05-01", "Ativo", db=db)
    assert v["idvinculo"] == 1
    assert v["status"] == "Ativo"

    with pytest.raises(ValueError, match="vinculos associados"):
        curso.deletar(1, db=db)

    v_atualizado = vinculo.atualizar(1, status="Graduado", data_saida="2025-12-01", db=db)
    assert v_atualizado["status"] == "Graduado"

    assert vinculo.deletar(1, db=db) is True
    assert curso.deletar(1, db=db) is True

    db.plano.insert_one({"id_projeto": 1, "mat_professor": "P100", "mat_estudante": "E101", "ano": 2024})
    db.cursa.insert_one({"mat_estudante": "E101", "id_turma": 1, "nota": 9.0})
    v2 = vinculo.criar("E101", None, "2022-05-01", "Ativo", db=db)

    assert estudante.deletar("E101", db=db) is True
    assert db.plano.count_documents({"mat_estudante": "E101"}) == 0
    assert db.plano.count_documents({"mat_estudante": None}) == 0
    assert db.cursa.count_documents({"mat_estudante": "E101"}) == 0
    assert vinculo.buscar_por_id(v2["idvinculo"], db=db)["mat_estudante"] is None


def test_migracao_direto_do_sql_universidade():
    db = FakeMongoDB()
    resumo = migrar_de_sql(db)

    assert resumo["departamento"] == 6
    assert resumo["usuario"] == 28
    assert resumo["professor"] == 15
    assert resumo["estudante"] == 13
    assert resumo["curso"] == 5
    assert resumo["vinculo"] == 13
    assert resumo["disciplina"] == 19
    assert resumo["turma"] == 27
    assert resumo["leciona"] == 22
    assert resumo["cursa"] > 50

    # Confere normalizacao de data com 1 digito ('1972/08/3' -> '1972-08-03'), arrays e UPDATE de chefe
    prof_h = db.usuario.find_one({"cpf": 11111111107})
    assert prof_h["data_nascimento"] == "1972-08-03"
    paul = db.usuario.find_one({"cpf": 22222222202})
    assert paul["email"] == ["bell@email.com"]
    dcomp = db.departamento.find_one({"cod_depto": "DCOMP"})
    assert dcomp["chefe"] == "P100"

    # Garante que todos os documentos respeitam chaves unicas e campos obrigatorios do $jsonSchema
    import re
    for colecao, schema in COLLECTION_SCHEMAS.items():
        docs = list(db[colecao].find())
        for doc in docs:
            for req in schema.get("required", []):
                assert req in doc and doc[req] is not None, f"{colecao} sem {req}: {doc}"
            for prop, rules in schema.get("properties", {}).items():
                val = doc.get(prop)
                if val is None:
                    continue
                if "enum" in rules:
                    assert val in rules["enum"], f"{colecao}.{prop}={val} fora de enum"
                if "maxLength" in rules and isinstance(val, str):
                    assert len(val) <= rules["maxLength"], f"{colecao}.{prop}={val} excede maxLength"
                if "pattern" in rules and isinstance(val, str):
                    assert re.match(rules["pattern"], val), f"{colecao}.{prop}={val} falha pattern"
        for keys, opts in UNIQUE_INDEXES.get(colecao, []):
            if not opts.get("unique"):
                continue
            vistos = set()
            for doc in docs:
                tupla = tuple(doc.get(k) for k, _ in keys)
                if any(v is None for v in tupla) and "partialFilterExpression" in opts:
                    continue
                assert tupla not in vistos, f"Chave duplicada em {colecao} ({opts.get('name')}): {tupla}"
                vistos.add(tupla)
