from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.checkpoint.memory import InMemorySaver

from app.agents.state import AgentState

from app.agents.nodes import (
    classify_node,
    documental_node,
    calculation_node,
    mixed_node,
    prepare_email_node,
    approval_node,
    execute_email_node,
    denied_node,
    conversation_node,
    out_of_scope_node,
    finish_node
)


def select_route(state: AgentState):

    return state["intent"]


def check_email_args(state: AgentState):

    if state.get("email_args"):
        return "approval"

    return "finish"


def check_approval(state: AgentState):

    if state.get("approved") is True:
        return "execute_email"

    return "denied"


def build_graph():

    builder = StateGraph(AgentState)

    builder.add_node("classify", classify_node)
    builder.add_node("documental", documental_node)
    builder.add_node("calculation", calculation_node)
    builder.add_node("mixed", mixed_node)

    builder.add_node(
        "prepare_email",
        prepare_email_node
    )

    builder.add_node("approval", approval_node)

    builder.add_node(
        "execute_email",
        execute_email_node
    )

    builder.add_node("denied", denied_node)

    builder.add_node(
        "conversation",
        conversation_node
    )

    builder.add_node(
        "out_of_scope",
        out_of_scope_node
    )

    builder.add_node("finish", finish_node)

    builder.add_edge(START, "classify")

    builder.add_conditional_edges(
        "classify",
        select_route,
        {
            "documental": "documental",
            "calculation": "calculation",
            "mixed": "mixed",
            "sensitive": "prepare_email",
            "conversation": "conversation",
            "out_of_scope": "out_of_scope"
        }
    )

    builder.add_conditional_edges(
        "prepare_email",
        check_email_args,
        {
            "approval": "approval",
            "finish": "finish"
        }
    )

    builder.add_conditional_edges(
        "approval",
        check_approval,
        {
            "execute_email": "execute_email",
            "denied": "denied"
        }
    )

    for node in [
        "documental",
        "calculation",
        "mixed",
        "conversation",
        "out_of_scope",
        "execute_email",
        "denied"
    ]:

        builder.add_edge(node, "finish")

    builder.add_edge("finish", END)

    return builder.compile(
        checkpointer=InMemorySaver()
    )


agent_graph = build_graph()