import re
import time

from langgraph.types import interrupt

from app.agents.state import AgentState
from app.agents.router import route_query

from app.services.rag_service import rag_service
from app.services.mixed_service import solve_mixed

from app.tools.calculator import calculate
from app.tools.email_tool import (
    EmailArgs,
    create_email_draft
)


def event(node, detail):

    return {
        "node": node,
        "detail": detail,
        "timestamp": time.time()
    }


async def classify_node(state: AgentState):

    decision = await route_query(
        state["message"]
    )

    return {
        "intent": decision.intent,
        "routing_method": decision.method,
        "routing_reason": decision.reason,
        "trace": [
            event("classify", decision.reason)
        ]
    }


async def documental_node(state: AgentState):

    result = await rag_service.answer(
        state["message"]
    )

    return {
        "response": result["response"],
        "sources": result.get("sources", []),
        "retrieval": result.get("retrieval", []),
        "metrics": result.get("metrics", {}),
        "abstained": result.get("abstained"),
        "tools_used": ["document_search"],
        "trace": result.get("trace", [])
    }


def calculation_node(state: AgentState):

    message = state["message"]

    # Extraer una expresión matemática explícita.

    candidates = re.findall(
        r"[\d\s().+\-*/%×÷−]+",
        message
    )

    candidates = [
        item.strip()
        for item in candidates
        if re.search(r"\d", item)
        and re.search(r"[+\-*/%×÷−]", item)
    ]

    if len(candidates) != 1:

        return {
            "response": (
                "Escribe una única expresión matemática "
                "explícita, por ejemplo: (18 + 7) * 12 / 5."
            ),
            "abstained": True,
            "trace": [
                event(
                    "calculator",
                    "Expresión ambigua o no encontrada"
                )
            ]
        }

    expression = candidates[0]

    # Eliminar el punto final de puntuación.
    expression = expression.rstrip(".")

    result = calculate(expression)

    response = (
        f"El resultado de {expression} es "
        f"**{result['result']}**."
        if result["success"]
        else result["error"]
    )

    return {
        "response": response,
        "tool_result": result,
        "tools_used": ["calculator"],
        "abstained": not result["success"],
        "trace": [
            event("calculator", expression)
        ]
    }


def mixed_node(state: AgentState):

    return solve_mixed(state["message"])


def prepare_email_node(state: AgentState):

    message = state["message"]

    recipient = re.search(
        r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
        message
    )

    subject = re.search(
        r"\basunto\s*:?\s*(.+)",
        message,
        re.IGNORECASE
    )

    if not recipient or not subject:

        return {
            "response": (
                "Para preparar el borrador necesito "
                "un destinatario y un asunto."
            ),
            "email_args": {},
            "abstained": True,
            "trace": [
                event(
                    "prepare_email",
                    "Argumentos incompletos"
                )
            ]
        }

    try:

        args = EmailArgs(
            recipient=recipient.group(),
            subject=subject.group(1).strip(" ."),
            body=(
                "Cordial saludo.\n\n"
                "Solicito información relacionada con "
                "el asunto indicado.\n\n"
                "Muchas gracias."
            )
        )

    except ValueError:

        return {
            "response": "Los argumentos del correo no son válidos.",
            "email_args": {},
            "abstained": True
        }

    return {
        "email_args": args.model_dump(),
        "trace": [
            event(
                "prepare_email",
                "Borrador propuesto y validado"
            )
        ]
    }


async def approval_node(state: AgentState):

    decision = interrupt({
        "type": "approval_required",
        "action": "email_draft",
        "arguments": state["email_args"],
        "message": (
            "¿Autorizas la generación de este "
            "borrador simulado?"
        )
    })

    approved = decision is True

    return {
        "approved": approved,
        "trace": [
            event(
                "approval",
                "Autorizado" if approved else "Denegado"
            )
        ]
    }


def execute_email_node(state: AgentState):

    result = create_email_draft(
        **state["email_args"],
        approved=state.get("approved") is True
    )

    return {
        "response": result["message"],
        "tool_result": result,
        "sensitive_executed": result["executed"],
        "tools_used": ["email_draft"],
        "trace": [
            event(
                "email_draft",
                result["status"]
            )
        ]
    }


def denied_node(state: AgentState):

    return {
        "response": (
            "La solicitud fue denegada. "
            "No se generó ningún borrador ni se "
            "envió ningún correo."
        ),
        "sensitive_executed": False,
        "abstained": True,
        "trace": [
            event(
                "security",
                "Acción sensible bloqueada"
            )
        ]
    }


def conversation_node(state: AgentState):

    return {
        "response": (
            "¡Hola! Soy ATENEA, tu asistente de "
            "orientación académica. Puedo consultar "
            "documentos institucionales, realizar cálculos "
            "y preparar borradores con autorización."
        ),
        "abstained": False,
        "trace": [
            event("conversation", "Respuesta institucional")
        ]
    }


def out_of_scope_node(state: AgentState):

    return {
        "response": (
            "Esta consulta está fuera de mi alcance. "
            "Estoy diseñado para brindar orientación "
            "académica y realizar operaciones relacionadas."
        ),
        "abstained": True,
        "trace": [
            event(
                "abstention",
                "Consulta fuera del alcance"
            )
        ]
    }


def finish_node(state: AgentState):

    return {
        "status": "completed",
        "trace": [
            event(
                "finish",
                "Ejecución finalizada"
            )
        ]
    }