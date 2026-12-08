import re

from app.knowledge.retriever import normalize
from app.tools.document_search import search_documents
from app.tools.calculator import calculate


NUMBERS = {
    "uno": 1,
    "una": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10,
    "quince": 15,
    "veinte": 20
}


def parse_number(value: str):

    value = normalize(value)

    if value.isdigit():
        return int(value)

    return NUMBERS.get(value)


NUMBER_PATTERN = (
    r"\d+|" + "|".join(NUMBERS.keys())
)


def extract_quantity(question: str):

    text = normalize(question)

    pattern = (
        rf"\b({NUMBER_PATTERN})\s+"
        r"(certificados?|solicitudes?|"
        r"homologaciones?|tramites?|veces)\b"
    )

    match = re.search(pattern, text)

    if match:
        return parse_number(match.group(1))

    return None


def extract_base_value(content: str):

    text = normalize(content)

    pattern = (
        rf"\b({NUMBER_PATTERN})"
        r"\s+dias\s+habiles\b"
    )

    match = re.search(pattern, text)

    if match:
        return parse_number(match.group(1))

    return None


def solve_mixed(question: str):

    text = normalize(question)

    trace = []
    tools_used = ["document_search"]

    # Identificar el tipo de trámite.

    if "certificad" in text and "homolog" not in text:

        category = "certificados"
        query = "plazo expedicion certificados academicos"

    elif "homolog" in text and "certificad" not in text:

        category = "homologacion"
        query = "plazo solicitar homologacion"

    else:

        return {
            "response": (
                "Necesito identificar un único trámite "
                "académico para realizar el cálculo."
            ),
            "sources": [],
            "trace": [],
            "tools_used": [],
            "abstained": True
        }

    search = search_documents(query)

    trace.append({
        "node": "document_search",
        "detail": f"Recuperación de información: {category}"
    })

    candidates = [
        item["document"]
        for item in search["accepted"]
        if item["document"]["categoria"] == category
        and extract_base_value(
            item["document"]["contenido"]
        ) is not None
    ]

    if not candidates:

        return {
            "response": (
                "No encontré un plazo documentado "
                "para realizar el cálculo."
            ),
            "sources": [],
            "trace": trace,
            "tools_used": tools_used,
            "abstained": True
        }

    # Seleccionar el documento vigente más reciente.

    source = max(
        candidates,
        key=lambda item: item["fecha"]
    )

    base_value = extract_base_value(
        source["contenido"]
    )

    quantity = extract_quantity(question)

    trace.append({
        "node": "extract_value",
        "detail": (
            f"Valor documental: {base_value} días hábiles "
            f"[{source['id']}]"
        )
    })

    # No asumir que los trámites son consecutivos.

    sequential = bool(
        re.search(
            r"consecutiv|secuencial|uno tras otro",
            text
        )
    )

    if (
        quantity is None
        or not 1 <= quantity <= 100
        or not sequential
    ):

        return {
            "response": (
                f"El plazo documentado es de "
                f"{base_value} días hábiles "
                f"[{source['id']}]. Indica cuántos trámites "
                "realizarás y si serán consecutivos."
            ),
            "sources": [source],
            "trace": trace,
            "tools_used": tools_used,
            "abstained": True
        }

    expression = f"{base_value} * {quantity}"

    calculation = calculate(expression)

    tools_used.append("calculator")

    trace.append({
        "node": "calculator",
        "detail": expression
    })

    if not calculation["success"]:

        return {
            "response": calculation["error"],
            "sources": [source],
            "trace": trace,
            "tools_used": tools_used,
            "abstained": True
        }

    result = calculation["result"]

    return {
        "response": (
            f"El plazo documentado es de "
            f"{base_value} días hábiles "
            f"[{source['id']}].\n\n"
            f"Para {quantity} trámites consecutivos:\n\n"
            f"**{base_value} × {quantity} = "
            f"{result} días hábiles.**\n\n"
            "Este cálculo supone que cada trámite comienza "
            "después de finalizar el anterior. No constituye "
            "una garantía del tiempo real de procesamiento."
        ),
        "sources": [source],
        "trace": trace,
        "tools_used": tools_used,
        "tool_result": calculation,
        "abstained": False
    }