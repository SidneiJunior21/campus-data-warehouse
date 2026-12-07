from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import resolve_db, serializar_doc


def criar(cpf, nome, data_nascimento=None, email=None, telefone=None, login=None, senha=None, db=None):
    doc = {
        "cpf": cpf,
        "nome": nome,
        "data_nascimento": data_nascimento,
        "email": email,
        "telefone": telefone,
        "login": login,
        "senha": senha,
    }
    with resolve_db(db) as database:
        res = database.usuario.insert_one(doc)
        criado = database.usuario.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.usuario.find().sort("nome", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_cpf(cpf, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.usuario.find_one({"cpf": cpf}))


def atualizar(cpf, nome=None, data_nascimento=None, email=None, telefone=None, login=None, senha=None, db=None):
    campos = {
        "nome": nome,
        "data_nascimento": data_nascimento,
        "email": email,
        "telefone": telefone,
        "login": login,
        "senha": senha,
    }
    updates = {k: v for k, v in campos.items() if v is not None}
    if not updates:
        return buscar_por_cpf(cpf, db=db)

    with resolve_db(db) as database:
        doc = database.usuario.find_one_and_update(
            {"cpf": cpf},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(cpf, db=None):
    with resolve_db(db) as database:
        database.estudante.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
        database.professor.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
        res = database.usuario.delete_one({"cpf": cpf})
        return res.deleted_count > 0
