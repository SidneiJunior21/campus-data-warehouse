from contextlib import contextmanager

from bson import ObjectId
from bson.errors import InvalidId

from src.db import mongo_session


@contextmanager
def resolve_db(db=None):
    """Reutiliza instancia de DB injetada (testes) ou abre sessao MongoDB."""
    if db is not None:
        yield db
    else:
        with mongo_session() as session_db:
            yield session_db


def serializar_doc(doc):
    """Converte ObjectId para string para exibicao e testes."""
    if doc is None:
        return None
    resultado = dict(doc)
    if "_id" in resultado:
        resultado["_id"] = str(resultado["_id"])
    return resultado


def parse_object_id(raw_id):
    """Converte string hexadecimal em ObjectId, lancando ValueError se invalido."""
    try:
        return ObjectId(str(raw_id))
    except (InvalidId, TypeError) as exc:
        raise ValueError(f"ID de documento invalido: '{raw_id}'.") from exc
