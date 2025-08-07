import logging
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from src.agent.service import AgentService
from webapp.dependency import agent_service_dependency
from webapp.dto import ChatHistoryRequestDTO, ChatRequestDTO

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/completions")
async def stream_message(
    request: ChatRequestDTO,
    service: AgentService = Depends(agent_service_dependency),
):
    """스트리밍 채팅 메시지를 보내고 AI 응답을 실시간으로 받습니다."""

    async def stream_chat_response() -> AsyncGenerator[str, None]:
        """스트리밍 채팅 응답을 생성합니다."""

        async for chunk in service.generate(request):
            yield chunk

    return StreamingResponse(stream_chat_response(), media_type="text/event-stream")


@router.post("/history")
async def get_history(
    request: ChatHistoryRequestDTO,
    service: AgentService = Depends(agent_service_dependency),
):
    """세션 ID로 채팅 히스토리를 조회합니다."""
    try:
        messages = await service.get_history(request.session_id)
        return messages

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"히스토리 조회 중 오류가 발생했습니다: {str(e)}"
        )


@router.get("/models")
async def get_supported_models():
    """지원하는 모델 목록을 조회합니다."""
    from src.agent.factory import get_agent_factory

    factory = get_agent_factory()

    return {
        "supported_models": factory.get_supported_models(),
        "total_models": len(factory.get_supported_models()),
    }
