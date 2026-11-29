from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from bson import ObjectId

from src.crud import curso, estudante, usuario, vinculo
from src.init_mongo import COLLECTION_SCHEMAS, UNIQUE_INDEXES, aplicar_esquema_e_indices
from src.migrate_from_postgres import MIGRATION_SPECS, migrar_dados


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


def test_esquema_cobre_todas_as_10_tabelas():
    esperadas = {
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
    }
    assert set(COLLECTION_SCHEMAS.keys()) == esperadas
    assert set(UNIQUE_INDEXES.keys()) == esperadas
    assert {spec[0] for spec in MIGRATION_SPECS} == esperadas


def test_aplicar_esquema_e_indices():
    db = FakeMongoDB()
    aplicar_esquema_e_indices(db)
    assert len(db.created_validators) == 10
    assert any(opts.get("unique") for _, opts in db.usuario.indexes)
    assert any(opts.get("unique") for _, opts in db.estudante.indexes)
    assert any(opts.get("unique") for _, opts in db.curso.indexes)


def test_migracao_postgres_para_mongodb_idempotente():
    db = FakeMongoDB()
    pg_cur = FakePgCursor(
        {
            "usuario": [
                {
                    "cpf": "33333333300",
                    "nome": "Lucas Ferreira",
                    "email": "lucas@ufs.br",
                    "data_nascimento": date(2002, 3, 10),
                    "telefone": None,
                    "endereco": "Aracaju",
                }
            ],
            "departamento": [{"cod_depto": "DCOMP", "nome": "Computacao", "orcamento": Decimal("150000.00")}],
            "curso": [{"cod_curso": "CC", "nome": "Ciencia da Computacao", "cod_depto": "DCOMP", "carga_horaria": 3200}],
            "estudante": [{"matricula": "20220001001", "cpf": "33333333300", "ano_ingresso": 2022}],
            "vinculo": [
                {
                    "id_vinculo_pg": 1,
                    "matricula": "20220001001",
                    "cod_curso": "CC",
                    "data_inicio": date(2022, 5, 1),
                    "data_fim": None,
                    "status": "ATIVO",
                }
            ],
        }
    )

    resumo1 = migrar_dados(pg_cur, db)
    resumo2 = migrar_dados(pg_cur, db)

    assert resumo1["usuario"] == 1
    assert resumo2["usuario"] == 1
    assert db.usuario.count_documents({}) == 1
    doc_usuario = db.usuario.find_one({"cpf": "33333333300"})
    assert doc_usuario["data_nascimento"] == "2002-03-10"
    assert isinstance(db.departamento.find_one({"cod_depto": "DCOMP"})["orcamento"], float)


def test_crud_usuario_e_cascata():
    db = FakeMongoDB()
    criado = usuario.criar("33333333300", "Lucas", "lucas@ufs.br", "2002-03-10", db=db)
    assert criado["cpf"] == "33333333300"

    atualizado = usuario.atualizar("33333333300", nome="Lucas Ferreira", db=db)
    assert atualizado["nome"] == "Lucas Ferreira"

    db.departamento.insert_one({"cod_depto": "DCOMP", "nome": "Computacao", "orcamento": 1000.0})
    curso.criar("CC", "Ciencia da Computacao", "DCOMP", 3200, db=db)
    estudante.criar("20220001001", "33333333300", 2022, db=db)
    vinculo.criar("20220001001", "CC", "2022-05-01", "ATIVO", db=db)

    assert usuario.deletar("33333333300", db=db) is True
    assert estudante.buscar_por_matricula("20220001001", db=db) is None
    assert vinculo.listar(db=db) == []


def test_integridade_referencial_estudante_curso_vinculo():
    db = FakeMongoDB()

    with pytest.raises(ValueError, match="usuario"):
        estudante.criar("20220001001", "99999999999", 2022, db=db)

    with pytest.raises(ValueError, match="departamento"):
        curso.criar("CC", "Ciencia da Computacao", "INEXISTENTE", 3200, db=db)

    usuario.criar("33333333300", "Lucas", "lucas@ufs.br", "2002-03-10", db=db)
    db.departamento.insert_one({"cod_depto": "DCOMP", "nome": "Computacao", "orcamento": 1000.0})
    estudante.criar("20220001001", "33333333300", 2022, db=db)
    curso.criar("CC", "Ciencia da Computacao", "DCOMP", 3200, db=db)

    with pytest.raises(ValueError, match="estudante"):
        vinculo.criar("00000000000", "CC", "2022-05-01", "ATIVO", db=db)

    with pytest.raises(ValueError, match="curso"):
        vinculo.criar("20220001001", "NAO_EXISTE", "2022-05-01", "ATIVO", db=db)

    v = vinculo.criar("20220001001", "CC", "2022-05-01", "ATIVO", db=db)
    assert v["status"] == "ATIVO"

    # Curso com vinculo ativo nao pode ser deletado
    with pytest.raises(ValueError, match="vinculos associados"):
        curso.deletar("CC", db=db)

    v_atualizado = vinculo.atualizar(v["_id"], status="CONCLUIDO", data_fim="2026-11-29", db=db)
    assert v_atualizado["status"] == "CONCLUIDO"

    assert vinculo.deletar(v["_id"], db=db) is True
    assert curso.deletar("CC", db=db) is True
