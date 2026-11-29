from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import resolve_db, serializar_doc


def _garantir_usuario_existe(database, cpf):
    if not database.usuario.find_one({"cpf": cpf}):
        raise ValueError(f"Integridade referencial: usuario com CPF '{cpf}' nao existe.")


def criar(matricula, cpf, ano_ingresso, db=None):
    with resolve_db(db) as database:
        _garantir_usuario_existe(database, cpf)
        doc = {
            "matricula": matricula,
            "cpf": cpf,
            "ano_ingresso": ano_ingresso,
        }
        res = database.estudante.insert_one(doc)
        criado = database.estudante.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.estudante.find().sort("matricula", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_matricula(matricula, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.estudante.find_one({"matricula": matricula}))


def atualizar(matricula, cpf=None, ano_ingresso=None, db=None):
    updates = {k: v for k, v in {"cpf": cpf, "ano_ingresso": ano_ingresso}.items() if v is not None}
    if not updates:
        return buscar_por_matricula(matricula, db=db)

    with resolve_db(db) as database:
        if cpf is not None:
            _garantir_usuario_existe(database, cpf)
        doc = database.estudante.find_one_and_update(
            {"matricula": matricula},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(matricula, db=None):
    """Remove estudante e aplica exclusao em cascata em vinculo e cursa."""
    with resolve_db(db) as database:
        database.vinculo.delete_many({"matricula": matricula})
        database.cursa.delete_many({"matricula": matricula})
        res = database.estudante.delete_one({"matricula": matricula})
        return res.deleted_count > 0
