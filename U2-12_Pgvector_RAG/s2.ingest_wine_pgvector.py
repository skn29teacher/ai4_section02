import os
from pathlib import Path
import psycopg
from datasets import load_dataset
from langchain_openai import OpenAIEmbeddings
from pgvector.psycopg import register_vector
from dotenv import load_dotenv
load_dotenv('.env',override=True)
PG_URI = os.getenv('PG_PSYCOPG_URI')
EMBED_MODEL = os.getenv('OPENAI_EMBEDDING_MODEL')

def main(sample_limit:int = 50)->None:
    print('hugginface 와인리뷰 데이터셋 로딩중.......')
    ds = load_dataset("james-burton/wine_reviews",split="train")
    
    valid_row = [
        r for r in ds.select(range(min(sample_limit,len(ds)))) 
            if (r.get('description') or "").strip()
    ]

    texts = [
        f"Variety: {r.get('variety') or 'Unknown'} | Contry: {r.get('country') or 'Unknown'} | "
        f"Points : {r.get('points') or 0} | Review : {r['description'].strip()}"
        for r in valid_row
    ]
