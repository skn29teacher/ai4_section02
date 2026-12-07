"""사용자별 장기 기억을 Qdrant 로컬 컬렉션에 저장하고 검색한다."""

import hashlib
import re
import unicodedata
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient, models


LOCAL_SIZE = 512
LIVE_SIZE = 1536
EMBED_MODEL = "text-embedding-3-small"


def lexical_vector(text: str) -> list[float]:
    """같은 문자 조각을 같은 벡터 자리에 더하는 키 없는 수업용 변환."""
    normalized = unicodedata.normalize("NFKC", text).casefold()
    compact = "".join(re.findall(r"[^\W_]", normalized))
    vector = [0.0] * LOCAL_SIZE
    if not compact:
        raise ValueError("벡터 검색에는 글자나 숫자가 하나 이상 필요합니다.")
    for size in range(1, 4):
        for offset in range(len(compact) - size + 1):
            fragment = compact[offset:offset + size].encode("utf-8")
            digest = hashlib.blake2b(fragment, digest_size=4).digest()
            index = int.from_bytes(digest, "little") % LOCAL_SIZE
            vector[index] += 1
    return vector


def semantic_vector(client, text: str) -> list[float]:
    response = client.embeddings.create(
        model=EMBED_MODEL, input=text, dimensions=LIVE_SIZE, encoding_format="float",
    )
    return response.data[0].embedding


class VectorMemory:
    def __init__(self, client: QdrantClient, api=None):
        self.client = client
        self.api = api
        self.name = "memories_openai_v1" if api else "memories_ngrams_v1"
        self.size = LIVE_SIZE if api else LOCAL_SIZE
        self.threshold = 0.30 if api else 0.20
        if not client.collection_exists(self.name):
            client.create_collection(
                collection_name=self.name,
                vectors_config=models.VectorParams(size=self.size, distance=models.Distance.COSINE),
            )
        vectors = client.get_collection(self.name).config.params.vectors
        if (not isinstance(vectors, models.VectorParams)
                or vectors.size != self.size or vectors.distance != models.Distance.COSINE):
            raise ValueError("기존 컬렉션의 벡터 차원 또는 거리 설정이 다릅니다. 새 --data-dir을 사용하세요.")

    def vector(self, text: str) -> list[float]:
        result = semantic_vector(self.api, text) if self.api else lexical_vector(text)
        if len(result) != self.size:
            raise ValueError("임베딩 차원과 컬렉션 설정이 다릅니다.")
        return result

    def remember(self, user: str, key: str, text: str) -> str:
        point_id = str(uuid5(NAMESPACE_URL, f"langgraph-memory/{user}/{key}"))
        point = models.PointStruct(
            id=point_id,
            vector=self.vector(text),
            payload={"user_id": user, "key": key, "text": text},
        )
        self.client.upsert(collection_name=self.name, points=[point], wait=True)
        return point_id

    def owner_filter(self, user: str) -> models.Filter:
        return models.Filter(must=[
            models.FieldCondition(key="user_id", match=models.MatchValue(value=user)),
        ])

    def search(self, user: str, question: str) -> list[dict]:
        points = self.client.query_points(
            collection_name=self.name, query=self.vector(question),
            query_filter=self.owner_filter(user), limit=2,
            score_threshold=self.threshold, with_payload=True,
        ).points
        return [
            {"id": str(point.id), "key": point.payload["key"],
             "text": point.payload["text"], "score": float(point.score)}
            for point in points
        ]

    def count(self, user: str) -> int:
        return self.client.count(
            collection_name=self.name, count_filter=self.owner_filter(user), exact=True,
        ).count
