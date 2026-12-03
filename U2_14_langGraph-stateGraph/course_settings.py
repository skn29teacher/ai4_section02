import os
from pathlib import Path

from dotenv import dotenv_values
from langchain_openai import ChatOpenAI


def build_model() -> ChatOpenAI:
    env_file = Path(os.environ.get("COURSE_ENV_FILE") or Path(__file__).with_name(".env"))
    settings = dotenv_values(env_file, interpolate=False)
    api_key = os.environ.get("OPENAI_API_KEY") or settings.get("OPENAI_API_KEY")
    if not api_key or not api_key.strip():
        raise SystemExit("프로젝트의 .env 파일에 OPENAI_API_KEY를 입력하세요.")

    model = os.environ.get("OPENAI_MODEL") or settings.get("OPENAI_MODEL") or "gpt-4.1-mini"
    return ChatOpenAI(model=model.strip(), api_key=api_key.strip(), temperature=0, timeout=30, max_retries=0)
