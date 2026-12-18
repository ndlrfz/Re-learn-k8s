import glob
import os
from db import get_connection


def run_migrations():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version VARCHAR(255) PRIMARY KEY,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            cursor.execute("SELECT version FROM schema_migrations")
            applied = {row["version"] for row in cursor.fetchall()}

            migration_files = sorted(glob.glob("migrations/*.sql"))
            for filepath in migration_files:
                version = os.path.basename(filepath)
                if version in applied:
                    continue

                print(f"Applying migration: {version}")
                with open(filepath, "r", encoding="utf-8") as f:
                    sql_script = f.read()

                # Eksekusi setiap statement yang dipisahkan ';'
                for statement in sql_script.split(";"):
                    stmt = statement.strip()
                    if stmt:
                        cursor.execute(stmt)

                cursor.execute(
                    "INSERT INTO schema_migrations (version) VALUES (%s)",
                    (version,),
                )
        conn.commit()
        print("All migrations are up to date.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    run_migrations()
