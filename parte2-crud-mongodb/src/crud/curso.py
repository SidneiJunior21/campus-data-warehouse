from pymongo import ASCENDING, ReturnDocument

from src.crud._helpers import resolve_db, serializar_doc


def _garantir_departamento_existe(database, cod_depto):
    if not database.departamento.find_one({"cod_depto": cod_depto}):
        raise ValueError(f"Integridade referencial: departamento '{cod_depto}' nao existe.")


def criar(cod_curso, nome, cod_depto, carga_horaria, db=None):
    with resolve_db(db) as database:
        _garantir_departamento_existe(database, cod_depto)
        doc = {
            "cod_curso": cod_curso,
            "nome": nome,
            "cod_depto": cod_depto,
            "carga_horaria": carga_horaria,
        }
        res = database.curso.insert_one(doc)
        criado = database.curso.find_one({"_id": res.inserted_id})
        return serializar_doc(criado)


def listar(db=None):
    with resolve_db(db) as database:
        docs = database.curso.find().sort("nome", ASCENDING)
        return [serializar_doc(d) for d in docs]


def buscar_por_codigo(cod_curso, db=None):
    with resolve_db(db) as database:
        return serializar_doc(database.curso.find_one({"cod_curso": cod_curso}))


def atualizar(cod_curso, nome=None, cod_depto=None, carga_horaria=None, db=None):
    updates = {
        k: v
        for k, v in {"nome": nome, "cod_depto": cod_depto, "carga_horaria": carga_horaria}.items()
        if v is not None
    }
    if not updates:
        return buscar_por_codigo(cod_curso, db=db)

    with resolve_db(db) as database:
        if cod_depto is not None:
            _garantir_departamento_existe(database, cod_depto)
        doc = database.curso.find_one_and_update(
            {"cod_curso": cod_curso},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return serializar_doc(doc)


def deletar(cod_curso, db=None):
    """Bloqueia exclusao se houver vinculos apontando para o curso."""
    with resolve_db(db) as database:
        if database.vinculo.count_documents({"cod_curso": cod_curso}) > 0:
            raise ValueError(
                f"Integridade referencial: nao e possivel deletar o curso '{cod_curso}' pois existem vinculos associados."
            )
        res = database.curso.delete_one({"cod_curso": cod_curso})
        return res.deleted_count > 0
