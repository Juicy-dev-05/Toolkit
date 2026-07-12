"""Database migration for the Toolkit."""

import sqlite3
from pathlib import Path

from server.settings.paths import DATABASE_DIR, DB_PATH


def run_migration():
    """Run the initial database migration."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    schema_path = Path(__file__).parent / "schema.sql"
    if not schema_path.exists():
        print(f"[migrate] Erro: schema.sql não encontrado em {schema_path}")
        return

    schema_sql = schema_path.read_text()

    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.executescript(schema_sql)
        conn.commit()
        print(f"[migrate] Banco de dados criado/atualizado em: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    run_migration()
