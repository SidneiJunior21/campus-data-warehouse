from contextlib import contextmanager

from pymongo import DESCENDING

from src.db import mongo_session


@contextmanager
def resolve_db(db=None):
    if db is not None:
        yield db
    else:
        with mongo_session() as session_db:
            yield session_db


def serializar_doc(doc):
    if doc is None:
        return None
    resultado = dict(doc)
    if "_id" in resultado:
        resultado["_id"] = str(resultado["_id"])
    return resultado


def proximo_id(database, colecao, campo):
    ultimo = next(iter(database[colecao].find({}, {campo: 1}).sort(campo, DESCENDING)), None)
    if not ultimo or ultimo.get(campo) is None:
        return 1
    return int(ultimo[campo]) + 1
