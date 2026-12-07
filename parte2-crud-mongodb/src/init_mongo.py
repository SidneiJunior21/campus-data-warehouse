from pymongo import ASCENDING
from pymongo.errors import CollectionInvalid, OperationFailure

from src.db import mongo_session

DATE_REGEX = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"

COLLECTION_SCHEMAS = {
    "usuario": {
        "bsonType": "object",
        "required": ["cpf", "nome"],
        "properties": {
            "cpf": {"bsonType": ["int", "long"]},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 100},
            "data_nascimento": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
            "email": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
            "telefone": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
            "login": {"bsonType": ["string", "null"], "maxLength": 45},
            "senha": {"bsonType": ["string", "null"], "maxLength": 32},
        },
    },
    "departamento": {
        "bsonType": "object",
        "required": ["cod_depto", "nome"],
        "properties": {
            "cod_depto": {"bsonType": "string", "minLength": 1, "maxLength": 5},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 50},
            "chefe": {"bsonType": ["string", "null"], "maxLength": 7},
            "orcamento": {
                "bsonType": ["double", "int", "long", "decimal", "null"],
                "minimum": 0,
                "exclusiveMinimum": True,
            },
            "comissal": {"bsonType": ["double", "int", "long", "decimal", "null"]},
        },
    },
    "professor": {
        "bsonType": "object",
        "required": ["mat_professor"],
        "properties": {
            "mat_professor": {"bsonType": "string", "minLength": 1, "maxLength": 7},
            "cpf": {"bsonType": ["int", "long", "null"]},
            "departamento": {"bsonType": ["string", "null"], "maxLength": 5},
            "formacao": {
                "bsonType": ["string", "null"],
                "enum": ["Graduação", "Especialização", "Mestrado", "Doutorado", None],
            },
            "data_admissao": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
            "tipo_jornada_trabalho": {
                "bsonType": ["string", "null"],
                "enum": ["20h", "40h", "DE", None],
            },
            "salario": {"bsonType": ["double", "int", "long", "decimal", "null"]},
        },
    },
    "curso": {
        "bsonType": "object",
        "required": ["idcurso", "nome", "turno"],
        "properties": {
            "idcurso": {"bsonType": ["int", "long"], "minimum": 1},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 100},
            "grau": {
                "bsonType": ["string", "null"],
                "enum": ["Bacharelado", "Licenciatura Plena", None],
            },
            "turno": {
                "bsonType": "string",
                "enum": ["Matutino", "Vespertino", "Noturno", "Turno Indefinido"],
            },
            "campus": {"bsonType": ["string", "null"], "maxLength": 100},
            "nivel": {
                "bsonType": ["string", "null"],
                "enum": ["Graduação", "Mestrado", "Doutorado", "Lato", None],
            },
        },
    },
    "estudante": {
        "bsonType": "object",
        "required": ["mat_estudante"],
        "properties": {
            "mat_estudante": {"bsonType": "string", "minLength": 1, "maxLength": 7},
            "cpf": {"bsonType": ["int", "long", "null"]},
            "mc": {"bsonType": ["double", "int", "long", "decimal", "null"]},
            "ano_ingresso": {"bsonType": ["int", "long", "null"]},
        },
    },
    "vinculo": {
        "bsonType": "object",
        "required": ["idvinculo"],
        "properties": {
            "idvinculo": {"bsonType": ["int", "long"], "minimum": 1},
            "mat_estudante": {"bsonType": ["string", "null"], "maxLength": 7},
            "curso": {"bsonType": ["int", "long", "null"]},
            "data_entrada": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
            "status": {
                "bsonType": ["string", "null"],
                "enum": ["Ativo", "Cancelada", "Formando", "Graduado", None],
            },
            "data_saida": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
        },
    },
    "projeto": {
        "bsonType": "object",
        "required": ["id_projeto"],
        "properties": {
            "id_projeto": {"bsonType": ["int", "long"]},
            "descricao": {"bsonType": ["string", "null"]},
        },
    },
    "plano": {
        "bsonType": "object",
        "required": ["mat_estudante", "ano"],
        "properties": {
            "id_projeto": {"bsonType": ["int", "long", "null"]},
            "mat_professor": {"bsonType": ["string", "null"], "maxLength": 7},
            "mat_estudante": {"bsonType": "string", "minLength": 1, "maxLength": 7},
            "ano": {"bsonType": ["int", "long"]},
        },
    },
    "disciplina": {
        "bsonType": "object",
        "required": ["cod_disc", "nome"],
        "properties": {
            "cod_disc": {"bsonType": "string", "minLength": 1, "maxLength": 8},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 40},
            "pre_req": {"bsonType": ["string", "null"], "maxLength": 8},
            "creditos": {"bsonType": ["int", "long", "null"], "minimum": 1, "maximum": 11},
            "depto_responsavel": {"bsonType": ["string", "null"], "maxLength": 5},
        },
    },
    "semestre": {
        "bsonType": "object",
        "required": ["ano", "semestre"],
        "properties": {
            "ano": {"bsonType": ["int", "long"]},
            "semestre": {"bsonType": ["int", "long"]},
            "data_inicio": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
            "data_fom": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
        },
    },
    "sala": {
        "bsonType": "object",
        "required": ["id_sala"],
        "properties": {
            "id_sala": {"bsonType": ["int", "long"]},
            "descricao": {"bsonType": ["string", "null"]},
        },
    },
    "horario": {
        "bsonType": "object",
        "required": ["id_horario", "dia", "slot"],
        "properties": {
            "id_horario": {"bsonType": ["int", "long"]},
            "dia": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "slot": {"bsonType": ["int", "long"]},
        },
    },
    "turma": {
        "bsonType": "object",
        "required": ["id_turma", "cod_disc"],
        "properties": {
            "id_turma": {"bsonType": ["int", "long"]},
            "cod_disc": {"bsonType": "string", "minLength": 1, "maxLength": 8},
            "numero": {"bsonType": ["int", "long", "null"]},
            "ano": {"bsonType": ["int", "long", "null"]},
            "semestre": {"bsonType": ["int", "long", "null"]},
        },
    },
    "leciona": {
        "bsonType": "object",
        "required": ["id_turma", "mat_professor"],
        "properties": {
            "id_turma": {"bsonType": ["int", "long"]},
            "mat_professor": {"bsonType": "string", "minLength": 1, "maxLength": 7},
        },
    },
    "alocacao": {
        "bsonType": "object",
        "required": ["id_turma", "id_horario"],
        "properties": {
            "id_turma": {"bsonType": ["int", "long"]},
            "id_horario": {"bsonType": ["int", "long"]},
            "id_sala": {"bsonType": ["int", "long", "null"]},
        },
    },
    "cursa": {
        "bsonType": "object",
        "required": ["mat_estudante", "id_turma"],
        "properties": {
            "mat_estudante": {"bsonType": "string", "minLength": 1, "maxLength": 7},
            "id_turma": {"bsonType": ["int", "long"]},
            "nota": {"bsonType": ["double", "int", "long", "decimal", "null"]},
        },
    },
}

UNIQUE_INDEXES = {
    "usuario": [
        ([("cpf", ASCENDING)], {"unique": True, "name": "uq_usuario_cpf"}),
        (
            [("login", ASCENDING)],
            {
                "unique": True,
                "partialFilterExpression": {"login": {"$type": "string"}},
                "name": "uq_usuario_login",
            },
        ),
    ],
    "departamento": [
        ([("cod_depto", ASCENDING)], {"unique": True, "name": "uq_departamento_cod"}),
    ],
    "professor": [
        ([("mat_professor", ASCENDING)], {"unique": True, "name": "uq_professor_mat"}),
        (
            [("cpf", ASCENDING)],
            {
                "unique": True,
                "partialFilterExpression": {"cpf": {"$type": "number"}},
                "name": "uq_professor_cpf",
            },
        ),
    ],
    "curso": [
        ([("idcurso", ASCENDING)], {"unique": True, "name": "uq_curso_id"}),
        (
            [("nome", ASCENDING), ("turno", ASCENDING), ("campus", ASCENDING), ("nivel", ASCENDING)],
            {"unique": True, "name": "uq_curso_natural"},
        ),
    ],
    "estudante": [
        ([("mat_estudante", ASCENDING)], {"unique": True, "name": "uq_estudante_mat"}),
        (
            [("cpf", ASCENDING)],
            {
                "unique": True,
                "partialFilterExpression": {"cpf": {"$type": "number"}},
                "name": "uq_estudante_cpf",
            },
        ),
    ],
    "vinculo": [
        ([("idvinculo", ASCENDING)], {"unique": True, "name": "uq_vinculo_id"}),
        ([("mat_estudante", ASCENDING), ("curso", ASCENDING)], {"name": "idx_vinculo_lookup"}),
    ],
    "projeto": [
        ([("id_projeto", ASCENDING)], {"unique": True, "name": "uq_projeto_id"}),
    ],
    "plano": [
        ([("mat_estudante", ASCENDING), ("ano", ASCENDING)], {"unique": True, "name": "uq_plano_pk"}),
    ],
    "disciplina": [
        ([("cod_disc", ASCENDING)], {"unique": True, "name": "uq_disciplina_cod"}),
    ],
    "semestre": [
        ([("ano", ASCENDING), ("semestre", ASCENDING)], {"unique": True, "name": "uq_semestre_pk"}),
    ],
    "sala": [
        ([("id_sala", ASCENDING)], {"unique": True, "name": "uq_sala_id"}),
    ],
    "horario": [
        ([("id_horario", ASCENDING)], {"unique": True, "name": "uq_horario_id"}),
    ],
    "turma": [
        ([("id_turma", ASCENDING)], {"unique": True, "name": "uq_turma_id"}),
        (
            [("cod_disc", ASCENDING), ("numero", ASCENDING), ("semestre", ASCENDING), ("ano", ASCENDING)],
            {"unique": True, "name": "uq_turma_oferta"},
        ),
    ],
    "leciona": [
        ([("id_turma", ASCENDING), ("mat_professor", ASCENDING)], {"unique": True, "name": "uq_leciona_pk"}),
    ],
    "alocacao": [
        ([("id_turma", ASCENDING), ("id_horario", ASCENDING)], {"unique": True, "name": "uq_alocacao_pk"}),
        (
            [("id_horario", ASCENDING), ("id_sala", ASCENDING)],
            {
                "unique": True,
                "partialFilterExpression": {"id_sala": {"$type": "number"}},
                "name": "uq_alocacao_sala",
            },
        ),
    ],
    "cursa": [
        ([("mat_estudante", ASCENDING), ("id_turma", ASCENDING)], {"unique": True, "name": "uq_cursa_pk"}),
    ],
}


def aplicar_esquema_e_indices(db):
    existentes = set(db.list_collection_names())
    for colecao, schema in COLLECTION_SCHEMAS.items():
        validator = {"$jsonSchema": schema}
        if colecao not in existentes:
            try:
                db.create_collection(
                    colecao,
                    validator=validator,
                    validationLevel="strict",
                    validationAction="error",
                )
            except CollectionInvalid:
                pass
        else:
            try:
                db.command(
                    {
                        "collMod": colecao,
                        "validator": validator,
                        "validationLevel": "strict",
                        "validationAction": "error",
                    }
                )
            except OperationFailure as exc:
                # No MongoDB Atlas M0 com role readWriteAnyDatabase, collMod nao e permitido (code 8000/13),
                # mas a colecao ja foi criada com seu validator via create_collection.
                if exc.code not in (13, 8000):
                    raise

        for keys, opts in UNIQUE_INDEXES.get(colecao, []):
            try:
                db[colecao].create_index(keys, **opts)
            except OperationFailure as exc:
                if exc.code in (85, 86) and "name" in opts:
                    db[colecao].drop_index(opts["name"])
                    db[colecao].create_index(keys, **opts)
                else:
                    raise


def inicializar_mongodb():
    with mongo_session() as db:
        aplicar_esquema_e_indices(db)
        print(f"Colecoes, validadores $jsonSchema e indices aplicados no banco '{db.name}'.")


if __name__ == "__main__":
    inicializar_mongodb()
