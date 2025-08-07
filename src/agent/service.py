import json
import uuid
from typing import AsyncGenerator, List

from langchain_core.callbacks import UsageMetadataCallbackHandler
from langchain_core.messages import AIMessageChunk, BaseMessage, HumanMessage
from langgraph.graph.state import CompiledStateGraph

from webapp.dto import ChatRequestDTO


class AgentService:
    def __init__(self, agent: CompiledStateGraph):
        self.agent = agent

    async def get_history(self, session_id: str) -> List[BaseMessage]:
        """세션 ID로 채팅 히스토리를 조회합니다."""
        try:
            # checkpointer에서 세션 상태 조회
            checkpointer = getattr(self.agent, "checkpointer", None)
            if checkpointer is None:
                print("No checkpointer available")
                return []

            # AsyncPostgresSaver는 비동기 메서드를 사용
            # thread_id는 문자열로 전달해야 함
            state = await checkpointer.aget_tuple(
                {"configurable": {"thread_id": session_id}}
            )

            if state is None:
                print(f"Session {session_id} not found")
                return []

            # CheckpointTuple에서 messages 추출
            # state.values 또는 state.checkpoint에서 messages를 찾아야 함
            if hasattr(state, "values") and state.values:
                messages = state.values.get("messages", [])
            elif hasattr(state, "checkpoint") and state.checkpoint:
                messages = state.checkpoint.get("channel_values", {}).get(
                    "messages", []
                )
            else:
                print(f"No messages found in state for session {session_id}")
                return []

            message_list = []
            for msg in messages:
                message_list.append(
                    {
                        "type": msg.__class__.__name__,
                        "content": msg.content,
                        "additional_kwargs": msg.additional_kwargs,
                    }
                )

            return message_list

        except ValueError:
            print(f"Invalid session ID format: {session_id}")
            raise ValueError(f"Invalid session ID format: {session_id}")
        except Exception as e:
            print(f"Error retrieving chat history for session {session_id}: {e}")
            raise Exception(f"Failed to retrieve chat history: {str(e)}")

    async def generate(self, request: ChatRequestDTO) -> AsyncGenerator[str, None]:
        session_id = request.session_id or uuid.uuid4()
        callbacks = [UsageMetadataCallbackHandler()]
        async for state_map in self.agent.astream(
            {"messages": [HumanMessage(content=request.message)]},
            config={
                "configurable": {
                    "thread_id": session_id,
                    "stream_usage": True,
                    "callbacks": callbacks,
                },
            },
            stream_mode="messages",
        ):
            message, metadata = state_map
            # if isinstance(message, AIMessage) and message.content:
            if isinstance(message, AIMessageChunk) and message.content:
                model_name = (
                    metadata.get("ls_model_name", "unknown")
                    if isinstance(metadata, dict)
                    else "unknown"
                )

                yield f"data: {json.dumps({'content': message.content, 'session_id': str(session_id), 'model': ''}, ensure_ascii=False)}\n\n"

        # print(f"usage: {callbacks[0].usage_metadata}")
        # 스트리밍 완료 신호
        yield f"data: {json.dumps({'content': '[DONE]', 'session_id': str(session_id), 'usage': callbacks[0].usage_metadata}, ensure_ascii=False)}\n\n"
        # yield f"data: {json.dumps({'content': '[DONE]', 'session_id': str(session_id)}, ensure_ascii=False)}\n\n"
