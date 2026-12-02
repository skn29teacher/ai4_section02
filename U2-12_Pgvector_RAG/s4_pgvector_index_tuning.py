# 검색속도를 높이는(vector) HNSW 벡터 인덱스 생성과 실행계획 확인
# 코사인 거리(<=>) 검색을 가속하려면 USING hnsw (embedding vector_cosine_ops) 인덱스 생성


import os
import psycopg
from dotenv import load_dotenv

PG_URI= os.getenv('PG_PSYCOPG_URI')

def main() -> None:
    with psycopg.connect(PG_URI, autocommit=True) as conn:
        conn.execute(
        """
            create index if not exists idx_wine_reviews_vec_hnsw
            on wine_reviews_vec
            USING hnsw ( embedding vector_cosine_ops)
            with (m=16, ef_construction = 64);
        """
        )
        print('HNSW 인덱스 생성 완료')
        sample = conn.execute("select embedding from wine_reivews_vec limit 1;").fetchone()
        vec_str = str(sample[0])
        print(vec_str)
if __name__=="__main__":
    main()