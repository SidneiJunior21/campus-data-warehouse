from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import proximo_id, resolve_db, serializar_doc


def criar(nome, turno, grau=None, campus=None, nivel=None, idcurso=None, db=None):
    with resolve_db(db) as database:
        curso_id = idcurso if idcurso is not None else proximo_id(database, "curso", "idcurso")
        doc = {
            "idcurso": curso_id,
            "nome": nome,
            "grau": grau,
            "turno": turno,
            "campus": campus,
            "nivel": nivel,
        }
        res = database.curso.insert_one(doc)
        criado = database.curso.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.curso.find().sort("idcurso", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_id(idcurso, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.curso.find_one({"idcurso": idcurso}))


def atualizar(idcurso, nome=None, grau=None, turno=None, campus=None, nivel=None, db=None):
    campos = {
        "nome": nome,
        "grau": grau,
        "turno": turno,
        "campus": campus,
        "nivel": nivel,
    }
    updates = {k: v for k, v in campos.items() if v is not None}
    if not updates:
        return buscar_por_id(idcurso, db=db)

    with resolve_db(db) as database:
        doc = database.curso.find_one_and_update(
            {"idcurso": idcurso},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(idcurso, db=None):
    with resolve_db(db) as database:
        if database.vinculo.count_documents({"curso": idcurso}) > 0:
            raise ValueError(
                f"Integridade referencial: nao e possivel deletar o curso '{idcurso}' pois existem vinculos associados."
            )
        res = database.curso.delete_one({"idcurso": idcurso})
        return res.deleted_count > 0
