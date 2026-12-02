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

def get_longterm_kb_store() -> PGVectorStore:
    engine = PGEngine.from_connection_string(url=PG_SQLALCHEMY_URI)
    ensure_vector_table_exists(engine, KB_TABLE_NAME,vector_size=1536)
    embeddings = OpenAIEmbeddings(
        model=EMBED_MODEL,        
    )
    return PGVectorStore.create_sync(
        engine=engine,
        table_name=KB_TABLE_NAME,
        embedding_service=embeddings
    )

def main() -> None:
    docs = load_chunked_korquad(doc_count=5)
    store = get_longterm_kb_store()
    store.add_documents(docs)
    print(f'장기 기억지식 테이블 {KB_TABLE_NAME}에 {len(docs)}개 청크 적재 완료')

    sample_query = docs[0].page_content[:45]
    hits = store.similarity_search_with_score(sample_query, k=2)
    print(f"\n[검색 테스트] 질의 : {sample_query}")
    for doc, dist in hits:
        print(f"    - 거리 = {dist:.4f} | 출처={doc.metadata.get('title')} | 내용={doc.page_content[:75]}...")
if __name__=="__main__":
    main()
