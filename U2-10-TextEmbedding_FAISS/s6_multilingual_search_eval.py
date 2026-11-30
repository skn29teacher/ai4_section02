# Pinecone(클라우드) vs FIASS(로컬) 비교 및 다국어)한/영 검색 검증


import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

load_dotenv('.env')

def main()->None:
    embeddings =  OpenAIEmbeddings(
        model=os.getenv('OPENAI_EMBEDDING_MODEL'),
        api_key=os.getenv('OPENAI_API_KEY')
    )
    english_wine_reviews = [
         Document(
            page_content="Crisp Marlborough Sauvignon Blanc bursting with lime zest, green apple, and herbaceous acidity; ideal for garlic butter shrimp.",
            metadata={"wine": "Marlborough Sauvignon Blanc"},
        ),
        Document(
            page_content="Full-bodied Napa Cabernet Sauvignon with blackberry, cassis, cedar oak, and firm tannins made for grilled ribeye steak.",
            metadata={"wine": "Napa Cabernet Sauvignon"},
        ),
        Document(
            page_content="Silky Pinot Noir showing wild strawberry, earthy mushroom notes, and gentle acidity that complements duck breast and risotto.",
            metadata={"wine": "Willamette Pinot Noir"},
        ),
    ]