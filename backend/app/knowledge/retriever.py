import json
import re
import unicodedata

from pathlib import Path
from rank_bm25 import BM25Okapi

from app.schemas.document import Document, SearchResult


DOCUMENTS_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "documents"
    / "documentos.json"
)


STOPWORDS = set(
    "el la los las de del un una unos unas en para por "
    "que es se al y o a me mi cual cuales como puedo "
    "debo quiero tengo".split()
)


def normalize(text: str) -> str:

    text = text.lower()

    text = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in text
        if not unicodedata.combining(char)
    )


def tokenize(text: str) -> list[str]:

    text = normalize(text)

    tokens = re.findall(r"[a-z0-9]+", text)

    return [
        token for token in tokens
        if token not in STOPWORDS
    ]


def detect_categories(query: str) -> set[str]:

    text = normalize(query)

    categories = set()

    patterns = {
        "homologacion": [
            "homolog",
            "reconocimiento de materias",
            "reconocer materias"
        ],
        "certificados": [
            "certificad",
            "constancia academica"
        ],
        "biblioteca": [
            "biblioteca",
            "libro"
        ],
        "matricula": [
            "matricul",
            "inscripcion academica"
        ]
    }

    for category, keywords in patterns.items():

        if any(keyword in text for keyword in keywords):
            categories.add(category)

    return categories


class KnowledgeRetriever:

    def __init__(self):

        self.documents: list[Document] = []
        self.bm25 = None

        self.load_documents()

    def load_documents(self):

        with open(
            DOCUMENTS_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        self.documents = [
            Document(**item)
            for item in data
        ]

        corpus = [
            tokenize(
                f"{doc.titulo} "
                f"{doc.categoria} "
                f"{doc.contenido}"
            )
            for doc in self.documents
        ]

        self.bm25 = BM25Okapi(corpus) if corpus else None

    def search(
        self,
        query: str,
        top_k: int = 3
    ) -> list[SearchResult]:

        if self.bm25 is None:
            return []

        tokens = tokenize(query)

        if not tokens:
            return []

        categories = detect_categories(query)

        scores = self.bm25.get_scores(tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )

        accepted = []
        rejected = []

        for index in ranked_indices:

            score = float(scores[index])

            if score <= 0:
                continue

            document = self.documents[index]

            category = normalize(document.categoria)

            if document.estado != "vigente":

                rejected.append(
                    SearchResult(
                        document=document,
                        score=round(score, 4),
                        accepted=False,
                        reason=(
                            f"Descartado: estado "
                            f"{document.estado}"
                        )
                    )
                )

                continue

            if categories and category not in categories:

                rejected.append(
                    SearchResult(
                        document=document,
                        score=round(score, 4),
                        accepted=False,
                        reason=(
                            "Descartado: categoría no relacionada"
                        )
                    )
                )

                continue

            accepted.append(
                SearchResult(
                    document=document,
                    score=round(score, 4),
                    accepted=True,
                    reason=(
                        "Documento vigente y temáticamente relevante"
                    )
                )
            )

        return accepted[:top_k] + rejected[:top_k]

    def get_documents(self) -> list[Document]:

        return self.documents


retriever = KnowledgeRetriever()