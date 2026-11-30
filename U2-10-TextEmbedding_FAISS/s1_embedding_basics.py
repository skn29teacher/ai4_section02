# 사전학습된 신경망 모델인 "text-embedding-3-small" 문장을 고정길이의 벡터로 반환
# 정해진 길이보다 짧은 문장은 /0 등으로 채우고 긴 문장은 앞이나 뒤를 기준으로 자른다
# 벡터 : 방향을 가지는 다차원 공간의 좌표
# 의미가 유사한 단어나 문장들은 다차원 공간에서 밀집형태를 띤다
# 1536차원은 256차원으로 차원축소를 효율성을 높은 모델

import os
import numpy as np
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv('.env',override=True)

def main()->None:
    #1. 기본 1536차원 임베딩 모델 초기화
    emb_full = OpenAIEmbeddings(
        model=os.getenv('OPENAI_EMBEDDING_MODEL'),
        api_key=os.getenv('OPENAI_LLM_MODEL')
    )
    #2. 차원을 256으로 축소한 경량 임베딩 모델 초기화
    emb_compact = OpenAIEmbeddings(
            model=os.getenv('OPENAI_EMBEDDING_MODEL'),,
            dimensions=256,
            api_key=os.getenv('OPENAI_LLM_MODEL')
        )
    sentences = [
        '버터와 마늘로 구운 새우 요리에는 산뜻한 화이트 와인이 잘 어울린다.',
        '갈릭 버터 쉬림프에는 산미가 좋은 소비뇽 블랄을 페어링한다.',
        '오늘 오후 서울 강남역 부근에 소나기가 내릴 예정이다.',
    ]
    vecs_1536 = np.array(emb_full.embed_documents(sentences), dtype=np.float32)
    vecs_256 = np.array(emb_compact.embed_documents(sentences), dtype=np.float32)

    print(f"[1536차원 행렬 Shape] : {vecs_1536.shape} dtype={vecs_1536.dtype}")
    print(f"[256차원 행렬 Shape] : {vecs_256.shape} dtype={vecs_256.dtype}")
    print(f"[첫 문장 벡터 앞 5개 값] : {vecs_1536[0][:5]}")
    print(f"L2 Norm(벡터길이) : {np.linalg.norm(vecs_1536[0]):.6f}")

if __name__ == "__main__":
    main()
