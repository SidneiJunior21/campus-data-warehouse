from pathlib import Path

from src.db import get_connection

SCHEMA_SQL = Path(__file__).resolve().parents[2] / "docs" / "universidade.sql"


def inicializar_banco(caminho_sql: Path = SCHEMA_SQL) -> None:
    sql = caminho_sql.read_text(encoding="utf-8")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("CREATE SCHEMA IF NOT EXISTS universidade;")
            cur.execute(sql)
            cur.execute(
                "SELECT setval('universidade.seq_turma', "
                "COALESCE((SELECT MAX(id_turma) FROM universidade.turma), 0));"
            )
            cur.execute(
                "SELECT setval(pg_get_serial_sequence('universidade.curso', 'idcurso'), "
                "COALESCE((SELECT MAX(idCurso) FROM universidade.curso), 0));"
            )
            cur.execute(
                "SELECT setval(pg_get_serial_sequence('universidade.vinculo', 'idvinculo'), "
                "COALESCE((SELECT MAX(idVinculo) FROM universidade.vinculo), 0));"
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    inicializar_banco()
    print(f"Script executado com sucesso: {SCHEMA_SQL.name}")
