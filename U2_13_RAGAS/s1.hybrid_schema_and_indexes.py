# 3종 인덱스
# HNSW vector_cosine_ops  : 문장의 의미적 유사성 탐색
# GIN pg_trgm : 문자열을 3글자 단위로 분해해서 인덱싱 한국어 조사 어미변화 복합어 고유명사 
    # 모델번호 부분일치 검색에 강점 postgreSQL 내장
# GIN tsvector : 공백 구두점 기준 토큰 매칭 ts_rank 기반 용어 빈도 점수 계산

# GENERATED ALWAYS AS(...) STORED 컬럼을사용하면 content가 insert될때 
    # tsv_content 자동 갱신 동기화 실수 방지

import os
import psycopg
from dotenv import load_dotenv

load_dotenv('.env',override=True)

PG_PSYCOPG_URI = os.getenv('PG_PSYCOPG_URI')
TABLE_NAME = 'korquad_hybrid_kb'
VECTOR_DIM = 1536

def init_hybrid_schema(reset:bool=False)->None:
    """pgvector + pg_trgm 확장과 하이브리드 검색용 테이블  복합 인덱스를 생성"""
    if not PG_PSYCOPG_URI:
        raise ValueError('.env PG_PSYCOPG_URI 설정확인')
    with psycopg.connect(PG_PSYCOPG_URI,autocommit=True) as conn:
        conn.execute("create extension if not exists vector;")
        conn.execute("create extension if not exists pg_trgm;")
        if reset:
            conn.execute(f"drop table if exists {TABLE_NAME};")
        conn.execute(
            f"""
            create table if not exists {TABLE_NAME}(
                id serial primary key,
                title text not null,
                chunck_index integer not null,
                total_chunks integer not null,
                content text not null,
                tsv_content tsvector generated always as (
                    to_tsvector('simple',coalesce(title,'') || ' ' || coalesce(content,''))
                )stored,
                embedding vector({VECTOR_DIM}) not null
            );
            """
        )
        # 1) 의미 유사도 검색용 HNSW 인덱스
        conn.execute(
            f"""
            CREATE INDEX IF NOT EXISTS idx_{TABLE_NAME}_hnsw
            ON {TABLE_NAME}
            USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64);
            """
        )

        # 2) 한국어 부분일치·조사변화 대응용 pg_trgm GIN 인덱스
        conn.execute(
            f"""
            CREATE INDEX IF NOT EXISTS idx_{TABLE_NAME}_trgm
            ON {TABLE_NAME}
            USING gin (content gin_trgm_ops);
            """
        )

        # 3) 토큰 기반 전문 검색용 tsvector GIN 인덱스
        conn.execute(
            f"""
            CREATE INDEX IF NOT EXISTS idx_{TABLE_NAME}_tsv
            ON {TABLE_NAME}
            USING gin (tsv_content);
            """
        )

        exts = conn.execute(
            """
            SELECT extname, extversion
            FROM pg_extension
            WHERE extname IN ('vector', 'pg_trgm')
            ORDER BY extname;
            """
        ).fetchall()
        indexes = conn.execute(
            """
            SELECT indexname, indexdef
            FROM pg_indexes
            WHERE tablename = %s
            ORDER BY indexname;
            """,
            (TABLE_NAME,),
        ).fetchall()

    print("=== 활성화된 PostgreSQL 확장 ===")
    for name, ver in exts:
        print(f"  - {name}: v{ver}")

    print(f"\n=== '{TABLE_NAME}' 복합 인덱스 목록 ({len(indexes)}개) ===")
    for idx_name, idx_def in indexes:
        print(f"  - {idx_name}")
        print(f"    {idx_def}")


if __name__ == "__main__":
    init_hybrid_schema(reset=False)

