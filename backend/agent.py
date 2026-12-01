
from langchain_groq import ChatGroq
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from backend.config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    validate_config,
)

from backend.tools import TOOLS, TOOL_MAP


SYSTEM_PROMPT = """
You are TechNova's IT Operations Assistant.

Choose tools when the user asks about incidents, servers, logs,
SLAs, or technical procedures.

Use the PDF knowledge-search tool for troubleshooting guidance.
Use structured-data tools for exact incident/server/log/SLA records.

You may call more than one tool when needed.

Never invent incident records, server metrics, or policy values.

Clearly distinguish facts returned by tools from your own
cautious interpretation.

Do not claim that a ticket was created or an infrastructure
change was performed.

If the user asks for a ticket, explain that this demo supports
a separate approval-gated request endpoint.
"""


def ask_agent(question: str) -> str:

    validate_config()

    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=0,
    ).bind_tools(TOOLS)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=question),
    ]

    for _ in range(6):

        response = llm.invoke(messages)
        messages.append(response)

        tool_calls = getattr(response, "tool_calls", []) or []

        if not tool_calls:
            content = response.content
            return content if isinstance(content, str) else str(content)

        for call in tool_calls:

            name = call.get("name")
            args = call.get("args", {})
            call_id = call.get("id")

            selected_tool = TOOL_MAP.get(name)

            if selected_tool is None:
                result = "Requested tool is not available."

            else:
                try:
                    result = selected_tool.invoke(args)

                except Exception:
                    result = "The requested tool could not be executed."

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call_id,
                )
            )

    return (
        "I reached the maximum number of tool-calling steps. "
        "Please narrow your question."
    )
