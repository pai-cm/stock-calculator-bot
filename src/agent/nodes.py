from typing import Annotated, Sequence, TypedDict

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import BaseMessage, SystemMessage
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
            # config={"callbacks": callbacks},
            config={**config},
        )
        return {
            "messages": [output_message],
        }
