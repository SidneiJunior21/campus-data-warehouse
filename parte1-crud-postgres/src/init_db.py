from pathlib import Path

from src.db import get_connection

SCHEMA_SQL = Path(__file__).resolve().parents[2] / "docs" / "universidade.sql"


def inicializar_banco(caminho_sql: Path = SCHEMA_SQL) -> None:
    sql = caminho_sql.read_text(encoding="utf-8")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    inicializar_banco()
    print(f"Script executado com sucesso: {SCHEMA_SQL.name}")
