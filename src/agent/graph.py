from typing import Literal

from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_upstage import ChatUpstage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from psycopg import AsyncConnection
from psycopg.rows import dict_row

from src.agent.nodes import AgentNode, LangGraphAgentState
from src.agent.settings import AgentSettings
from src.agent.tools import calculator, get_stock_price


def route_tools(
    state: LangGraphAgentState,
) -> Literal[END, "tools"]:  # type: ignore
    """
    Use in the conditional_edge to route to the ToolNode if the last message
    has tool calls. Otherwise, route to the end.
    """
    messages = state.get("messages", [])
    if not messages:
        raise ValueError(f"No messages found in input state to tool_edge: {state}")
    ai_message = messages[-1]
    if isinstance(ai_message, AIMessage) and ai_message.tool_calls:
        return "tools"
    return END


async def create_langgraph_agent(model: str) -> CompiledStateGraph:
    tools = [
        get_stock_price,
        calculator,
    ]

    # OpenAI LLM 생성
    llm = ChatOpenAI(model=model)
    # llm = ChatUpstage(
    #     model=model,
    # )

    tool_llm = llm.bind_tools(tools)
    agent_node = AgentNode(llm=tool_llm)
    tool_node = ToolNode(tools=tools)

    settings = AgentSettings()

    conn = await AsyncConnection.connect(
        settings.DATABASE_URL,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,  # type: ignore
    )
    checkpointer = AsyncPostgresSaver(conn)  # type: ignore
    # await checkpointer.setup()
    graph_builder = StateGraph(LangGraphAgentState)
    graph_builder.add_node("agent", agent_node)
    graph_builder.add_node("tools", tool_node)
    graph_builder.add_edge(START, "agent")
    graph_builder.add_edge("tools", "agent")
    graph_builder.add_conditional_edges("agent", tools_condition)

    return graph_builder.compile(checkpointer=checkpointer)
