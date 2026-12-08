from pydantic import BaseModel
from typing import Literal


class Document(BaseModel):

    id: str
    titulo: str
    categoria: str

    estado: Literal[
        "vigente",
        "historico",
        "no_verificado",
        "intervenido"
    ]

    fecha: str
    contenido: str


class SearchResult(BaseModel):

    document: Document
    score: float
    accepted: bool
    reason: str