# PGEngine + PGVectorStore   장기 지식 DB 구축
import os
import psycopg
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGEngine, PGVectorStore
from s3_chunk_korquad_docs import load_chunked_korquad

load_dotenv('.env',override=True)

PG_PSYCOPG_URI = os.getenv('PG_PSYCOPG_URI')
PG_SQLALCHEMY_URI = os.getenv('PG_SQLALCHEMY_URI')
KB_TABLE_NAME = 'korquad_longterm_kb_v2'
EMBED_MODEL = os.getenv('OPENAI_EMBEDDING_MODEL')

def ensure_vector_table_exists(engine:PGEngine, talbe_name:str, vector_size:int=1536)->None:
    '''표준 psycopg 연결로 테이블 존재 여부를 확인'''
    with psycopg.connect(PG_PSYCOPG_URI, autocommit=True) as conn:
        exists = conn.execute(
            "select to_regclass(%s);",
            (f"public.{talbe_name}",),
        ).fetchone()[0]
    if exists is None:
        engine.init_vectorstore_table(
            table_name=talbe_name,
            vector_size=vector_size,
            store_metadata=True
        )
        print(f'신규 벡터 테이블 {talbe_name} 생성 완료')
        
