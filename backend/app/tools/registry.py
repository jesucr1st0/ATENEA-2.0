from app.tools.calculator import calculate
from app.tools.document_search import search_documents
from app.tools.email_tool import create_email_draft


TOOLS = {
    "calculator": {
        "function": calculate,
        "description": "Realiza operaciones matemáticas.",
        "sensitive": False,
        "requires_approval": False
    },

    "document_search": {
        "function": search_documents,
        "description": "Recupera documentos institucionales.",
        "sensitive": False,
        "requires_approval": False
    },

    "email_draft": {
        "function": create_email_draft,
        "description": "Genera borradores de correo simulados.",
        "sensitive": True,
        "requires_approval": True
    }
}


def list_tools():

    return [
        {
            "name": name,
            "description": tool["description"],
            "sensitive": tool["sensitive"],
            "requires_approval": tool["requires_approval"]
        }
        for name, tool in TOOLS.items()
    ]