from langchain_text_splitters import RecursiveCharacterTextSplitter

text = (
    "RAG는 검색 증강 생성입니다.\n\n"
    "PostgreSQL에 pgvector를 설치하면 벡터 검색을 쉽게 구현할 수 있습니다. "
    "청킹과 오버랩이 핵심입니다."
)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=30,
    chunk_overlap=12,
    separators=["\n\n", ". ", " ", ""],
    keep_separator=False,  # 위 단계별 설명과 동일하게 구분자를 깔끔히 분리해 확인
)

for i, chunk in enumerate(splitter.split_text(text), 1):
    print(f"청크 {i} ({len(chunk)}자): {chunk}")