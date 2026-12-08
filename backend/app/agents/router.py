import json
import re

from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.knowledge.retriever import normalize
from app.services.llm_service import llm_service


class RouteDecision(BaseModel):

    model_config = ConfigDict(extra="forbid")

    intent: Literal[
        "documental",
        "calculation",
        "mixed",
        "sensitive",
        "conversation",
        "out_of_scope"
    ]

    method: Literal["rules", "llm", "fallback"]

    reason: str


ACADEMIC_TERMS = [
    "homolog",
    "certificad",
    "biblioteca",
    "matricula",
    "academico",
    "prestamo",
    "libros",
    "secretaria"
]


CALCULATION_TERMS = [
    "calcula",
    "multiplica",
    "divide",
    "suma",
    "resta",
    "porcentaje",
    "cuanto seria",
    "cuanto es",
    "cuanto tiempo",
    "en total",
    "consecutiv"
]


async def route_query(message: str) -> RouteDecision:

    text = normalize(message)

    has_academic = any(
        term in text
        for term in ACADEMIC_TERMS
    )

    has_calculation = any(
        term in text
        for term in CALCULATION_TERMS
    )

    has_expression = bool(
        re.search(
            r"\d+\s*[+\-*/×÷]\s*\d+",
            text
        )
    )

    # Las acciones sensibles tienen prioridad.

    if re.search(
        r"\b(envia|enviar|redacta|redactar|manda)\b",
        text
    ) and ("correo" in text or "email" in text):

        return RouteDecision(
            intent="sensitive",
            method="rules",
            reason="Solicitud relacionada con un correo."
        )

    # Consultas que combinan conocimiento y cálculo.

    has_mixed_signal = bool(
      re.search(
        r"consecutiv|secuencial|uno tras otro|"
        r"multiplica|en total|veces",
        text
      )
    )

    if has_academic and (
      has_mixed_signal or has_expression
    ):

        return RouteDecision(
            intent="mixed",
            method="rules",
            reason="Consulta académica con posible cálculo."
        )
    if has_academic:

        return RouteDecision(
            intent="documental",
            method="rules",
            reason="Consulta sobre información institucional."
        )

    if has_expression or has_calculation:

        return RouteDecision(
            intent="calculation",
            method="rules",
            reason="Solicitud de operación matemática."
        )


    if re.fullmatch(
        r"(hola|buenos dias|buenas tardes|gracias)[!. ]*",
        text
    ):

        return RouteDecision(
            intent="conversation",
            method="rules",
            reason="Saludo o interacción básica."
        )

    # Clasificación experimental mediante el modelo.

    prompt = """
Clasifica la consulta del usuario.

Categorías permitidas:

documental: información académica.
calculation: operación matemática.
mixed: información académica y cálculo.
sensitive: solicitud de una acción sensible.
conversation: saludo o pregunta sobre ATENEA.
out_of_scope: solicitud ajena a la orientación académica.

Devuelve exclusivamente un objeto JSON:

{"intent": "categoria"}

Consulta:
""" + json.dumps(message, ensure_ascii=False)

    try:

        result = await llm_service.generate(prompt)

        raw = result["response"]

        match = re.search(
            r"\{[^{}]*\}",
            raw,
            re.DOTALL
        )

        if not match:
            raise ValueError("JSON no encontrado.")

        decision = json.loads(match.group())

        return RouteDecision(
            intent=decision["intent"],
            method="llm",
            reason="Clasificación estructurada del modelo."
        )

    except Exception:

        return RouteDecision(
            intent="out_of_scope",
            method="fallback",
            reason="No se pudo clasificar con suficiente fiabilidad."
        )