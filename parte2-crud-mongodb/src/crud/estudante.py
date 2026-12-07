from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import resolve_db, serializar_doc


def _garantir_usuario_existe(database, cpf):
    if not database.usuario.find_one({"cpf": cpf}):
        raise ValueError(f"Integridade referencial: usuario com CPF '{cpf}' nao existe.")


def criar(mat_estudante, cpf=None, mc=None, ano_ingresso=None, db=None):
    with resolve_db(db) as database:
        if cpf is not None:
            _garantir_usuario_existe(database, cpf)
        doc = {
            "mat_estudante": mat_estudante,
            "cpf": cpf,
            "mc": mc,
            "ano_ingresso": ano_ingresso,
        }
        res = database.estudante.insert_one(doc)
        criado = database.estudante.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.estudante.find().sort("mat_estudante", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_matricula(mat_estudante, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.estudante.find_one({"mat_estudante": mat_estudante}))


def atualizar(mat_estudante, cpf=None, mc=None, ano_ingresso=None, db=None):
    campos = {"cpf": cpf, "mc": mc, "ano_ingresso": ano_ingresso}
    updates = {k: v for k, v in campos.items() if v is not None}
    if not updates:
        return buscar_por_matricula(mat_estudante, db=db)

    with resolve_db(db) as database:
        if cpf is not None:
            _garantir_usuario_existe(database, cpf)
        doc = database.estudante.find_one_and_update(
            {"mat_estudante": mat_estudante},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(mat_estudante, db=None):
    with resolve_db(db) as database:
        database.vinculo.update_many({"mat_estudante": mat_estudante}, {"$set": {"mat_estudante": None}})
        database.plano.update_many({"mat_estudante": mat_estudante}, {"$set": {"mat_estudante": None}})
        database.cursa.delete_many({"mat_estudante": mat_estudante})
        res = database.estudante.delete_one({"mat_estudante": mat_estudante})
        return res.deleted_count > 0
