import json
from typing import Annotated, Sequence, TypedDict

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage, ToolMessage
from langchain_core.runnables import Runnable, RunnableConfig
from langgraph.graph.message import add_messages


class LangGraphAgentState(TypedDict):
    # messages는 복수개의 BaseMessage를 담은 List 타입.
    messages: Annotated[Sequence[BaseMessage], add_messages]


class AgentNode:

    def __init__(self, llm: Runnable):
        system_prompt = ChatPromptTemplate(
            [
                SystemMessage(content="당신은 주가 계산을 도와주는 AI Agent입니다"),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )
        self.chain = system_prompt | llm

    async def __call__(
        self, state: LangGraphAgentState, config: RunnableConfig
    ) -> LangGraphAgentState:
        messages = state["messages"]
        callbacks = config.get("configurable", {}).get("callbacks", [])
        output_message = await self.chain.ainvoke(
            {"messages": messages},
            config={"callbacks": callbacks},
            # config={**config},
        )
        return {
            "messages": [output_message],
        }


class BasicToolNode:
    """마지막 메시지에서 Tool Calls를 붙여야 함"""

    def __init__(self, tools: list) -> None:
        self.tools_by_name = {tool.name: tool for tool in tools}

    def __call__(self, state: LangGraphAgentState) -> LangGraphAgentState:
        if messages := state.get("messages", []):
            message = messages[-1]
        else:
            raise ValueError("No message found in input")

        if not isinstance(message, AIMessage) or not message.tool_calls:
            return {"messages": []}

        outputs = []
        for tool_call in message.tool_calls:
            tool_result = self.tools_by_name[tool_call["name"]].invoke(
                tool_call["args"]
            )
            outputs.append(
                ToolMessage(
                    content=json.dumps(tool_result),
                    name=tool_call["name"],
                    tool_call_id=tool_call["id"],
                )
            )

        return {"messages": outputs}
