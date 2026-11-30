# 로컬 FAISS 검색을 @tool로 캡슐화해 에이전트 연동
# pydantic Basemodel + @tool + bind_tools + <untrusted_tool_output> 격리방어 패턴
# 동적 필터 추출 : LLM이 사용자 질의에서 검색어 조회수 스타일 필터를 추출해 로컬 FAISS검색 도구를 실행

import json
import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pydantic import BaseModel, Field

load_dotenv(".env", override=True)
INDEX_DIR = Path("faiss_wine_store")

embeddings = OpenAIEmbeddings(
    model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

if not INDEX_DIR.exists():
    raise FileNotFoundError("먼저 s4_langchain_faiss_store.py를 실행해 faiss_wine_store를 생성하세요.")

faiss_store = FAISS.load_local(
    str(INDEX_DIR),
    embeddings,
    allow_dangerous_deserialization=True,
)

class LocalFaissSearchInput(BaseModel):
    flavor_query: str = Field(..., description="요리의 풍미, 재료, 조리법이 담긴 검색 문장")
    k: int = Field(default=2, ge=1, le=5, description="반환할 후보 와인 수 (1~5)")
    wine_style: Literal["all", "red", "white", "sparkling"] = Field(
        default="all",
        description="와인 스타일 메타데이터 필터",
    )
    