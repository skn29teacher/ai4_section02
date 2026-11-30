import os
import re
from pathlib import Path
from urllib.request import Request,urlopen

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv(".env", override=True)

INDEX_DIR = Path("faiss_wine_pdf_store")
PDF_PATH = Path("data/Food-Pairing-Guide.pdf")
PDF_URL = "https://newyorkwines.org/wp-content/uploads/2024/09/Food-Pairing-Guide-with-jpegs-M1-CMYK-HR.pdf"

RED_GRAPES = {"pinot noir", "cabernet franc", "marquette", "merlot", "cabernet sauvignon", "syrah"}
WHITE_GRAPES = {"chardonnay", "sauvignon blanc", "riesling", "gewürztraminer", "pinot gris"}


def ensure_pdf_file(pdf_path: Path = PDF_PATH, url: str = PDF_URL) -> Path:
    """로컬에 PDF가 없으면 공식 가이드를 다운로드한다."""
    if pdf_path.exists():
        return pdf_path

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=30) as resp:
        pdf_path.write_bytes(resp.read())
    print(f"PDF 다운로드 완료 -> {pdf_path.resolve()}")
    return pdf_path


def infer_wine_style(text: str) -> str:
    """본문 텍스트에서 와인 스타일(red / white / sparkling / rose / unknown)을 추론한다."""
    lowered = text.lower()
    if "sparkling" in lowered:
        return "sparkling"
    if "rosé" in lowered or "rose" in lowered:
        return "rose"
    if any(grape in lowered for grape in RED_GRAPES):
        return "red"
    if any(grape in lowered for grape in WHITE_GRAPES):
        return "white"
    return "unknown"


def clean_pdf_text(text: str) -> str:
    """PDF 추출 텍스트의 과도한 공백과 개행을 정리한다."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_and_save_faiss_from_pdf(pdf_path: Path = PDF_PATH) -> FAISS:
    target_pdf = ensure_pdf_file(pdf_path)
    loader = PyPDFLoader(str(target_pdf))
    pages = loader.load()

    cleaned_pages: list[Document] = []
    for page in pages:
        content = clean_pdf_text(page.page_content)
        if not content:
            continue
        cleaned_pages.append(
            Document(
                page_content=content,
                metadata={
                    "source": str(target_pdf),
                    "file_type": "pdf",
                    "page": page.metadata.get("page", 0),
                },
            )
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(cleaned_pages)

    for chunk in chunks:
        chunk.metadata["style"] = infer_wine_style(chunk.page_content)

    embeddings = OpenAIEmbeddings(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(str(INDEX_DIR))
    print(f"PDF {len(cleaned_pages)}페이지 -> {len(chunks)}개 청크 인덱싱 완료 ({INDEX_DIR.resolve()})")
    return vector_store


def load_and_search_pdf_store() -> None:
    embeddings = OpenAIEmbeddings(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    loaded_store = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    query = "beef or mushroom dishes with earthy notes"
    results = loaded_store.similarity_search_with_score(
        query,
        k=3,
        filter={"style": "red"},
    )

    print(f"\n[PDF + 필터(style='red') 검색 결과] 질의: {query}")
    for doc, l2_score in results:
        preview = doc.page_content.replace("\n", " ")[:180]
        print(f"- L2={l2_score:.4f} | p.{doc.metadata.get('page')} | style={doc.metadata.get('style')} | {preview}...")


if __name__ == "__main__":
    build_and_save_faiss_from_pdf(PDF_PATH)
    load_and_search_pdf_store()


# 문서를 잘게 쪼개서 -> 저장 ->검색
# 문서 로드(loader pdf) -> FAISS 인덱싱 ->사용자 질의 -> 유사도기반으로 설정한 k값개수만큼 문서를 반환
# LLM을 통해 사용자 질의(한국어)로 FAISS에 등록된 문서들을 검새해서 답변을 한국어      
