import httpx
from config import GEMINI_API_KEY, EMBEDDING_MODEL, EMBEDDING_DIMENSIONS

GEMINI_EMBED_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{EMBEDDING_MODEL}:batchEmbedContents"
)
BATCH_LIMIT = 50


class Embedder:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Add it to .env or your hosting environment variables."
            )
        self.client = httpx.Client(timeout=60.0)

    def _embed_texts(self, texts: list[str], task_type: str) -> list[list[float]]:
        if not texts:
            return []

        vectors: list[list[float]] = []
        headers = {
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json",
        }

        for i in range(0, len(texts), BATCH_LIMIT):
            batch = texts[i : i + BATCH_LIMIT]
            payload = {
                "requests": [
                    {
                        "model": f"models/{EMBEDDING_MODEL}",
                        "content": {"parts": [{"text": text}]},
                        "taskType": task_type,
                        "outputDimensionality": EMBEDDING_DIMENSIONS,
                    }
                    for text in batch
                ]
            }

            response = self.client.post(GEMINI_EMBED_URL, headers=headers, json=payload)
            if response.status_code >= 400:
                raise RuntimeError(
                    f"Embedding API error ({response.status_code}): {response.text}"
                )

            data = response.json()
            vectors.extend(item["values"] for item in data["embeddings"])

        return vectors

    def embed(self, text: str) -> list:
        return self._embed_texts([text], task_type="RETRIEVAL_QUERY")[0]

    def embed_batch(self, texts: list[str]) -> list:
        return self._embed_texts(texts, task_type="RETRIEVAL_DOCUMENT")
