import argparse
import re
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from pymongo import ReplaceOne

from src.db import BASE_DIR, get_pg_cursor, mongo_session
from src.init_mongo import aplicar_esquema_e_indices

DEFAULT_SQL_PATH = BASE_DIR.parent / "docs" / "universidade.sql"


def _normalizar_valor(valor):
    if isinstance(valor, (date, datetime)):
        return valor.strftime("%Y-%m-%d")
    if isinstance(valor, Decimal):
        if valor == int(valor):
            return int(valor)
        return float(valor)
    return valor


def _normalizar_linha(row):
    return {k: _normalizar_valor(v) for k, v in dict(row).items()}


MIGRATION_SPECS = [
    ("usuario", "SELECT cpf, nome, data_nascimento, email, telefone, login, senha FROM universidade.usuario;", ("cpf",)),
    ("departamento", "SELECT cod_depto, nome, chefe, orcamento, comissal FROM universidade.departamento;", ("cod_depto",)),
    (
        "professor",
        "SELECT mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario FROM universidade.professor;",
        ("mat_professor",),
    ),
    ("curso", "SELECT idCurso AS idcurso, nome, grau, turno, campus, nivel FROM universidade.curso;", ("idcurso",)),
    ("estudante", "SELECT mat_estudante, cpf, MC AS mc, ano_ingresso FROM universidade.estudante;", ("mat_estudante",)),
    (
        "vinculo",
        "SELECT idVinculo AS idvinculo, mat_estudante, curso, data_entrada, status, data_saida FROM universidade.vinculo;",
        ("idvinculo",),
    ),
    ("projeto", "SELECT id_projeto, descricao FROM universidade.projeto;", ("id_projeto",)),
    ("plano", "SELECT id_projeto, mat_professor, mat_estudante, ano FROM universidade.plano;", ("mat_estudante", "ano")),
    ("disciplina", "SELECT cod_disc, nome, pre_req, creditos, depto_responsavel FROM universidade.disciplina;", ("cod_disc",)),
    ("semestre", "SELECT ano, semestre, data_inicio, data_fom FROM universidade.semestre;", ("ano", "semestre")),
    ("sala", "SELECT id_sala, descricao FROM universidade.sala;", ("id_sala",)),
    ("horario", "SELECT id_horario, dia, slot FROM universidade.horario;", ("id_horario",)),
    ("turma", "SELECT id_turma, cod_disc, numero, ano, semestre FROM universidade.turma;", ("id_turma",)),
    ("leciona", "SELECT id_turma, mat_professor FROM universidade.leciona;", ("id_turma", "mat_professor")),
    ("alocacao", "SELECT id_turma, id_horario, id_sala FROM universidade.alocacao;", ("id_turma", "id_horario")),
    ("cursa", "SELECT mat_estudante, id_turma, nota FROM universidade.cursa;", ("mat_estudante", "id_turma")),
]

SQL_TABLE_COLUMNS = {
    "usuario": [
        ("cpf", "int"),
        ("nome", "str"),
        ("data_nascimento", "date"),
        ("email", "array_str"),
        ("telefone", "array_str"),
        ("login", "str"),
        ("senha", "str"),
    ],
    "departamento": [
        ("cod_depto", "str"),
        ("nome", "str"),
        ("chefe", "str"),
        ("orcamento", "num"),
        ("comissal", "num"),
    ],
    "professor": [
        ("mat_professor", "str"),
        ("cpf", "int"),
        ("departamento", "str"),
        ("formacao", "str"),
        ("data_admissao", "date"),
        ("tipo_jornada_trabalho", "str"),
        ("salario", "num"),
    ],
    "curso": [
        ("idcurso", "int"),
        ("nome", "str"),
        ("grau", "str"),
        ("turno", "str"),
        ("campus", "str"),
        ("nivel", "str"),
    ],
    "estudante": [
        ("mat_estudante", "str"),
        ("cpf", "int"),
        ("mc", "num"),
        ("ano_ingresso", "int"),
    ],
    "vinculo": [
        ("idvinculo", "int"),
        ("mat_estudante", "str"),
        ("curso", "int"),
        ("data_entrada", "date"),
        ("status", "str"),
        ("data_saida", "date"),
    ],
    "projeto": [("id_projeto", "int"), ("descricao", "str")],
    "plano": [
        ("id_projeto", "int"),
        ("mat_professor", "str"),
        ("mat_estudante", "str"),
        ("ano", "int"),
    ],
    "disciplina": [
        ("cod_disc", "str"),
        ("nome", "str"),
        ("pre_req", "str"),
        ("creditos", "int"),
        ("depto_responsavel", "str"),
    ],
    "semestre": [
        ("ano", "int"),
        ("semestre", "int"),
        ("data_inicio", "date"),
        ("data_fom", "date"),
    ],
    "sala": [("id_sala", "int"), ("descricao", "str")],
    "horario": [("id_horario", "int"), ("dia", "str"), ("slot", "int")],
    "turma": [
        ("id_turma", "int"),
        ("cod_disc", "str"),
        ("numero", "int"),
        ("ano", "int"),
        ("semestre", "int"),
    ],
    "leciona": [("id_turma", "int"), ("mat_professor", "str")],
    "alocacao": [("id_turma", "int"), ("id_horario", "int"), ("id_sala", "int")],
    "cursa": [("mat_estudante", "str"), ("id_turma", "int"), ("nota", "num")],
}

KEY_FIELDS_BY_COLLECTION = {colecao: keys for colecao, _, keys in MIGRATION_SPECS}

_INSERT_RE = re.compile(
    r"INSERT\s+INTO\s+universidade\.([a-zA-Z0-9_]+)\s+VALUES\s*\((.+)\)\s*$",
    re.IGNORECASE | re.DOTALL,
)
_UPDATE_RE = re.compile(
    r"UPDATE\s+universidade\.([a-zA-Z0-9_]+)\s+SET\s+([a-zA-Z0-9_]+)\s*=\s*(.+?)\s+WHERE\s+([a-zA-Z0-9_]+)\s*=\s*(.+?)\s*$",
    re.IGNORECASE | re.DOTALL,
)


def _split_sql_values(values_str):
    tokens = []
    buf = []
    in_quote = False
    i = 0
    n = len(values_str)
    while i < n:
        ch = values_str[i]
        if ch == "'":
            if in_quote and i + 1 < n and values_str[i + 1] == "'":
                buf.append("'")
                i += 2
                continue
            in_quote = not in_quote
            buf.append(ch)
        elif ch == "," and not in_quote:
            tokens.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    if buf or values_str.endswith(","):
        tokens.append("".join(buf).strip())
    return tokens


def _parse_sql_literal(token):
    token = token.strip()
    if token.upper() == "NULL":
        return None
    if len(token) >= 2 and token[0] == "'" and token[-1] == "'":
        return token[1:-1]
    return token


def _converter_tipo(raw_val, kind):
    if raw_val is None:
        return None
    if kind == "str":
        return str(raw_val)
    if kind == "int":
        return int(raw_val)
    if kind == "num":
        num = float(raw_val)
        return int(num) if num.is_integer() else num
    if kind == "date":
        partes = re.split(r"[-/]", str(raw_val).strip())
        if len(partes) == 3:
            return f"{int(partes[0]):04d}-{int(partes[1]):02d}-{int(partes[2]):02d}"
        return str(raw_val)
    if kind == "array_str":
        texto = str(raw_val).strip()
        if texto.startswith("{") and texto.endswith("}"):
            texto = texto[1:-1].strip()
        if not texto:
            return []
        itens = []
        for item in texto.split(","):
            limpo = item.strip()
            if len(limpo) >= 2 and limpo[0] == '"' and limpo[-1] == '"':
                limpo = limpo[1:-1]
            itens.append(limpo)
        return itens
    return raw_val


def extrair_dados_do_sql(sql_path=DEFAULT_SQL_PATH):
    """Interpreta INSERTs e UPDATEs de docs/universidade.sql para dicionarios por colecao."""
    conteudo = Path(sql_path).read_text(encoding="utf-8")
    dados = {colecao: [] for colecao in SQL_TABLE_COLUMNS}

    for stmt in conteudo.split(";"):
        limpo = stmt.strip()
        if not limpo:
            continue

        m_ins = _INSERT_RE.match(limpo)
        if m_ins:
            tabela = m_ins.group(1).lower()
            if tabela not in SQL_TABLE_COLUMNS:
                continue
            colunas = SQL_TABLE_COLUMNS[tabela]
            tokens = _split_sql_values(m_ins.group(2))
            doc = {}
            for (col_nome, col_tipo), tok in zip(colunas, tokens):
                doc[col_nome] = _converter_tipo(_parse_sql_literal(tok), col_tipo)
            dados[tabela].append(doc)
            continue

        m_upd = _UPDATE_RE.match(limpo)
        if m_upd:
            tabela = m_upd.group(1).lower()
            if tabela not in SQL_TABLE_COLUMNS:
                continue
            col_map = dict(SQL_TABLE_COLUMNS[tabela])
            set_col = m_upd.group(2).lower()
            set_val = _converter_tipo(_parse_sql_literal(m_upd.group(3)), col_map[set_col])
            where_col = m_upd.group(4).lower()
            where_val = _converter_tipo(_parse_sql_literal(m_upd.group(5)), col_map[where_col])
            for doc in dados[tabela]:
                if doc.get(where_col) == where_val:
                    doc[set_col] = set_val

    return dados


def _gravar_lote(colecao_obj, operacoes):
    if not operacoes:
        return
    if hasattr(colecao_obj, "bulk_write"):
        colecao_obj.bulk_write(operacoes, ordered=False)
    else:
        for op in operacoes:
            colecao_obj.replace_one(op._filter, op._doc, upsert=True)


def migrar_dados(pg_cur, mongo_db):
    aplicar_esquema_e_indices(mongo_db)
    resumo = {}

    for colecao, sql, key_fields in MIGRATION_SPECS:
        pg_cur.execute(sql)
        rows = pg_cur.fetchall()
        ops = []
        for row in rows:
            doc = _normalizar_linha(row)
            filtro = {k: doc[k] for k in key_fields}
            ops.append(ReplaceOne(filtro, doc, upsert=True))
        _gravar_lote(mongo_db[colecao], ops)
        resumo[colecao] = len(ops)

    return resumo


def migrar_de_sql(mongo_db, sql_path=DEFAULT_SQL_PATH):
    """Popula as 16 colecoes no MongoDB diretamente a partir de docs/universidade.sql."""
    aplicar_esquema_e_indices(mongo_db)
    dados = extrair_dados_do_sql(sql_path)
    resumo = {}

    for colecao, _, key_fields in MIGRATION_SPECS:
        docs = dados.get(colecao, [])
        ops = [ReplaceOne({k: doc[k] for k in key_fields}, doc, upsert=True) for doc in docs]
        _gravar_lote(mongo_db[colecao], ops)
        resumo[colecao] = len(ops)

    return resumo


def executar_migracao(from_sql=False, sql_path=DEFAULT_SQL_PATH):
    if from_sql:
        with mongo_session() as mongo_db:
            resumo = migrar_de_sql(mongo_db, sql_path=sql_path)
            print(f"Carga inicial via SQL ({Path(sql_path).name}) -> MongoDB concluida:")
            for colecao, qtd in resumo.items():
                print(f"  - {colecao}: {qtd} documento(s)")
            return resumo

    with get_pg_cursor() as pg_cur, mongo_session() as mongo_db:
        resumo = migrar_dados(pg_cur, mongo_db)
        print("Migracao PostgreSQL -> MongoDB concluida:")
        for colecao, qtd in resumo.items():
            print(f"  - {colecao}: {qtd} documento(s)")
        return resumo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Migra dados iniciais para o MongoDB.")
    parser.add_argument(
        "--from-sql",
        action="store_true",
        help="Carrega os dados diretamente de docs/universidade.sql sem conectar ao PostgreSQL.",
    )
    parser.add_argument(
        "--sql-path",
        default=str(DEFAULT_SQL_PATH),
        help="Caminho alternativo para o arquivo universidade.sql.",
    )
    args = parser.parse_args()
    executar_migracao(from_sql=args.from_sql, sql_path=args.sql_path)
