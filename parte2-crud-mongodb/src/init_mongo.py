from pymongo import ASCENDING
from pymongo.errors import CollectionInvalid

from src.db import mongo_session

DATE_REGEX = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
CPF_REGEX = r"^[0-9]{11}$"

COLLECTION_SCHEMAS = {
    "usuario": {
        "bsonType": "object",
        "required": ["cpf", "nome", "email", "data_nascimento"],
        "properties": {
            "cpf": {"bsonType": "string", "pattern": CPF_REGEX},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 120},
            "email": {"bsonType": "string", "minLength": 3, "maxLength": 120},
            "data_nascimento": {"bsonType": "string", "pattern": DATE_REGEX},
            "telefone": {"bsonType": ["string", "null"], "maxLength": 20},
            "endereco": {"bsonType": ["string", "null"], "maxLength": 200},
        },
    },
    "departamento": {
        "bsonType": "object",
        "required": ["cod_depto", "nome", "orcamento"],
        "properties": {
            "cod_depto": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 120},
            "orcamento": {"bsonType": ["double", "int", "decimal"], "minimum": 0},
        },
    },
    "curso": {
        "bsonType": "object",
        "required": ["cod_curso", "nome", "cod_depto", "carga_horaria"],
        "properties": {
            "cod_curso": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 120},
            "cod_depto": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "carga_horaria": {"bsonType": "int", "minimum": 1},
        },
    },
    "professor": {
        "bsonType": "object",
        "required": ["cpf", "nome", "tipo_jornada", "formacao", "salario", "cod_depto"],
        "properties": {
            "cpf": {"bsonType": "string", "pattern": CPF_REGEX},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 120},
            "tipo_jornada": {"bsonType": "string", "enum": ["20h", "40h", "DE"]},
            "formacao": {
                "bsonType": "string",
                "enum": ["Graduacao", "Especializacao", "Mestrado", "Doutorado"],
            },
            "salario": {"bsonType": ["double", "int", "decimal"], "exclusiveMinimum": 0},
            "cod_depto": {"bsonType": "string", "minLength": 1, "maxLength": 10},
        },
    },
    "estudante": {
        "bsonType": "object",
        "required": ["matricula", "cpf", "ano_ingresso"],
        "properties": {
            "matricula": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "cpf": {"bsonType": "string", "pattern": CPF_REGEX},
            "ano_ingresso": {"bsonType": "int", "minimum": 1960},
        },
    },
    "vinculo": {
        "bsonType": "object",
        "required": ["matricula", "cod_curso", "data_inicio", "status"],
        "properties": {
            "id_vinculo_pg": {"bsonType": ["int", "null"]},
            "matricula": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "cod_curso": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "data_inicio": {"bsonType": "string", "pattern": DATE_REGEX},
            "data_fim": {"bsonType": ["string", "null"], "pattern": DATE_REGEX},
            "status": {
                "bsonType": "string",
                "enum": ["ATIVO", "TRANCADO", "CONCLUIDO", "CANCELADO"],
            },
        },
    },
    "disciplina": {
        "bsonType": "object",
        "required": ["cod_disciplina", "nome", "cod_depto", "cr_total"],
        "properties": {
            "cod_disciplina": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "nome": {"bsonType": "string", "minLength": 1, "maxLength": 120},
            "cod_depto": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "cr_total": {"bsonType": "int", "minimum": 1},
        },
    },
    "turma": {
        "bsonType": "object",
        "required": ["cod_disciplina", "ano", "periodo", "codigo_turma", "vagas"],
        "properties": {
            "id_turma_pg": {"bsonType": ["int", "null"]},
            "cod_disciplina": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "ano": {"bsonType": "int", "minimum": 2000},
            "periodo": {"bsonType": "int", "enum": [1, 2, 3, 4]},
            "codigo_turma": {"bsonType": "string", "minLength": 1, "maxLength": 10},
            "horario": {"bsonType": ["string", "null"], "maxLength": 40},
            "local": {"bsonType": ["string", "null"], "maxLength": 60},
            "vagas": {"bsonType": "int", "minimum": 1},
        },
    },
    "leciona": {
        "bsonType": "object",
        "required": ["cpf_professor", "id_turma_pg"],
        "properties": {
            "cpf_professor": {"bsonType": "string", "pattern": CPF_REGEX},
            "id_turma_pg": {"bsonType": "int", "minimum": 1},
        },
    },
    "cursa": {
        "bsonType": "object",
        "required": ["matricula", "id_turma_pg"],
        "properties": {
            "matricula": {"bsonType": "string", "minLength": 1, "maxLength": 15},
            "id_turma_pg": {"bsonType": "int", "minimum": 1},
            "nota": {"bsonType": ["double", "int", "decimal", "null"], "minimum": 0, "maximum": 10},
        },
    },
}

UNIQUE_INDEXES = {
    "usuario": [
        ([("cpf", ASCENDING)], {"unique": True, "name": "uq_usuario_cpf"}),
        ([("email", ASCENDING)], {"unique": True, "name": "uq_usuario_email"}),
    ],
    "departamento": [
        ([("cod_depto", ASCENDING)], {"unique": True, "name": "uq_departamento_cod"}),
    ],
    "curso": [
        ([("cod_curso", ASCENDING)], {"unique": True, "name": "uq_curso_cod"}),
    ],
    "professor": [
        ([("cpf", ASCENDING)], {"unique": True, "name": "uq_professor_cpf"}),
    ],
    "estudante": [
        ([("matricula", ASCENDING)], {"unique": True, "name": "uq_estudante_matricula"}),
        ([("cpf", ASCENDING)], {"unique": True, "name": "uq_estudante_cpf"}),
    ],
    "vinculo": [
        ([("matricula", ASCENDING), ("cod_curso", ASCENDING), ("data_inicio", ASCENDING)], {"name": "idx_vinculo_lookup"}),
    ],
    "disciplina": [
        ([("cod_disciplina", ASCENDING)], {"unique": True, "name": "uq_disciplina_cod"}),
    ],
    "turma": [
        (
            [
                ("cod_disciplina", ASCENDING),
                ("ano", ASCENDING),
                ("periodo", ASCENDING),
                ("codigo_turma", ASCENDING),
            ],
            {"unique": True, "name": "uq_turma_oferta"},
        ),
    ],
    "leciona": [
        ([("cpf_professor", ASCENDING), ("id_turma_pg", ASCENDING)], {"unique": True, "name": "uq_leciona_pk"}),
    ],
    "cursa": [
        ([("matricula", ASCENDING), ("id_turma_pg", ASCENDING)], {"unique": True, "name": "uq_cursa_pk"}),
    ],
}


def aplicar_esquema_e_indices(db):
    """Cria ou atualiza validadores $jsonSchema e indices unicos em todas as colecoes."""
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
            db.command(
                {
                    "collMod": colecao,
                    "validator": validator,
                    "validationLevel": "strict",
                    "validationAction": "error",
                }
            )

        for keys, opts in UNIQUE_INDEXES.get(colecao, []):
            db[colecao].create_index(keys, **opts)


def inicializar_mongodb():
    with mongo_session() as db:
        aplicar_esquema_e_indices(db)
        print(f"Colecoes, validadores $jsonSchema e indices aplicados no banco '{db.name}'.")


if __name__ == "__main__":
    inicializar_mongodb()
