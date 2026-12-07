from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import proximo_id, resolve_db, serializar_doc


def _garantir_estudante_existe(database, mat_estudante):
    if not database.estudante.find_one({"mat_estudante": mat_estudante}):
        raise ValueError(f"Integridade referencial: estudante com matricula '{mat_estudante}' nao existe.")


def _garantir_curso_existe(database, idcurso):
    if not database.curso.find_one({"idcurso": idcurso}):
        raise ValueError(f"Integridade referencial: curso com ID '{idcurso}' nao existe.")


def criar(
    mat_estudante=None,
    curso=None,
    data_entrada=None,
    status="Ativo",
    data_saida=None,
    idvinculo=None,
    db=None,
):
    with resolve_db(db) as database:
        if mat_estudante is not None:
            _garantir_estudante_existe(database, mat_estudante)
        if curso is not None:
            _garantir_curso_existe(database, curso)

        vinculo_id = idvinculo if idvinculo is not None else proximo_id(database, "vinculo", "idvinculo")
        doc = {
            "idvinculo": vinculo_id,
            "mat_estudante": mat_estudante,
            "curso": curso,
            "data_entrada": data_entrada,
            "status": status,
            "data_saida": data_saida,
        }
        res = database.vinculo.insert_one(doc)
        criado = database.vinculo.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.vinculo.find().sort("idvinculo", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_id(idvinculo, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.vinculo.find_one({"idvinculo": idvinculo}))


def atualizar(idvinculo, mat_estudante=None, curso=None, data_entrada=None, status=None, data_saida=None, db=None):
    campos = {
        "mat_estudante": mat_estudante,
        "curso": curso,
        "data_entrada": data_entrada,
        "status": status,
        "data_saida": data_saida,
    }
    updates = {k: v for k, v in campos.items() if v is not None}
    if not updates:
        return buscar_por_id(idvinculo, db=db)

    with resolve_db(db) as database:
        if mat_estudante is not None:
            _garantir_estudante_existe(database, mat_estudante)
        if curso is not None:
            _garantir_curso_existe(database, curso)
        doc = database.vinculo.find_one_and_update(
            {"idvinculo": idvinculo},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(idvinculo, db=None):
    with resolve_db(db) as database:
        res = database.vinculo.delete_one({"idvinculo": idvinculo})
        return res.deleted_count > 0
