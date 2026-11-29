from pymongo import DESCENDING, ReturnDocument

from src.crud._helpers import parse_object_id, resolve_db, serializar_doc


def _garantir_estudante_existe(database, matricula):
    if not database.estudante.find_one({"matricula": matricula}):
        raise ValueError(f"Integridade referencial: estudante com matricula '{matricula}' nao existe.")


def _garantir_curso_existe(database, cod_curso):
    if not database.curso.find_one({"cod_curso": cod_curso}):
        raise ValueError(f"Integridade referencial: curso '{cod_curso}' nao existe.")


def criar(matricula, cod_curso, data_inicio, status="ATIVO", data_fim=None, db=None):
    with resolve_db(db) as database:
        _garantir_estudante_existe(database, matricula)
        _garantir_curso_existe(database, cod_curso)
        doc = {
            "matricula": matricula,
            "cod_curso": cod_curso,
            "data_inicio": data_inicio,
            "data_fim": data_fim,
            "status": status,
        }
        res = database.vinculo.insert_one(doc)
        criado = database.vinculo.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.vinculo.find().sort("data_inicio", DESCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_id(id_vinculo, db=None):
    oid = parse_object_id(id_vinculo)
    with resolve_db(db) as database:
        return serializar_doc(database.vinculo.find_one({"_id": oid}))


def atualizar(id_vinculo, matricula=None, cod_curso=None, data_inicio=None, data_fim=None, status=None, db=None):
    oid = parse_object_id(id_vinculo)
    updates = {
        k: v
        for k, v in {
            "matricula": matricula,
            "cod_curso": cod_curso,
            "data_inicio": data_inicio,
            "data_fim": data_fim,
            "status": status,
        }.items()
        if v is not None
    }
    if not updates:
        return buscar_por_id(id_vinculo, db=db)

    with resolve_db(db) as database:
        if matricula is not None:
            _garantir_estudante_existe(database, matricula)
        if cod_curso is not None:
            _garantir_curso_existe(database, cod_curso)
        doc = database.vinculo.find_one_and_update(
            {"_id": oid},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(id_vinculo, db=None):
    oid = parse_object_id(id_vinculo)
    with resolve_db(db) as database:
        res = database.vinculo.delete_one({"_id": oid})
        return res.deleted_count > 0
