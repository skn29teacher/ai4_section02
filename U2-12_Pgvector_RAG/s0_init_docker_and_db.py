import os
from pathlib import Path
from urllib.parse import urlparse, urlunparse
import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), override=True)
PG_URI = os.getenv("PG_PSYCOPG_URI", "postgresql://postgres:postgres@localhost:5432/ai_longterm_db")


def ensure_database_and_extension() -> None:
    parsed = urlparse(PG_URI)
    target_db = parsed.path.lstrip("/") or "ai_longterm_db"

    # 1. 기본 관리용 'postgres' DB에 먼저 접속하여 대상 DB 존재 여부 확인
    admin_uri = urlunparse(parsed._replace(path="/postgres"))
    with psycopg.connect(admin_uri, autocommit=True) as admin_conn:
        exists = admin_conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s;",
            (target_db,),
        ).fetchone()

        if not exists:
            safe_db_ident = target_db.replace('"', '""')
            admin_conn.execute(f'CREATE DATABASE "{safe_db_ident}";')
            print(f" 데이터베이스 '{target_db}' 신규 생성 완료!")
        else:
            print(f" 데이터베이스 '{target_db}'가 이미 존재합니다.")

    # 2. 대상 DB(ai_longterm_db)에 접속해 pgvector 확장 활성화
    with psycopg.connect(PG_URI, autocommit=True) as target_conn:
        target_conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        ext = target_conn.execute(
            "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
        ).fetchone()
        info = target_conn.execute("SELECT current_database(), inet_server_port();").fetchone()
        print(f" 현재 접속 DB={info[0]} (포트={info[1]}) | pgvector 확장={ext}")


if __name__ == "__main__":
    ensure_database_and_extension()