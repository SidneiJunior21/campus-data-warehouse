from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import resolve_db, serializar_doc


def criar(cpf, nome, email, data_nascimento, telefone=None, endereco=None, db=None):
    doc = {
        "cpf": cpf,
        "nome": nome,
        "email": email,
        "data_nascimento": data_nascimento,
        "telefone": telefone,
        "endereco": endereco,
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


def atualizar(cpf, nome=None, email=None, data_nascimento=None, telefone=None, endereco=None, db=None):
    campos = {
        "nome": nome,
        "email": email,
        "data_nascimento": data_nascimento,
        "telefone": telefone,
        "endereco": endereco,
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
    """Remove usuario e aplica exclusao em cascata em estudante/professor vinculados."""
    with resolve_db(db) as database:
        estudantes = list(database.estudante.find({"cpf": cpf}, {"matricula": 1}))
        matriculas = [e["matricula"] for e in estudantes if "matricula" in e]
        if matriculas:
            database.vinculo.delete_many({"matricula": {"$in": matriculas}})
            database.cursa.delete_many({"matricula": {"$in": matriculas}})
            database.estudante.delete_many({"cpf": cpf})

        if database.professor.find_one({"cpf": cpf}):
            database.leciona.delete_many({"cpf_professor": cpf})
            database.professor.delete_many({"cpf": cpf})

        res = database.usuario.delete_one({"cpf": cpf})
        return res.deleted_count > 0
