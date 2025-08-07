from typing import Optional
from pydantic import BaseModel, Field


class OkDTO(BaseModel):
    ok: bool = Field(default=True)


class ExistDTO(BaseModel):
    exist: bool


class ErrorResponseDTO(BaseModel):
    message: str = Field(default="잘못된 요청입니다.", description="에러 메시지")
    code: str = Field(default="InvalidRequestException", description="에러 코드")


class ChatRequestDTO(BaseModel):
    message: str = Field(
        default="엔비디아 5주랑 아마존 8주를 두명이 돈을 모아 사려고 하는데, 각자 얼마나 돈 챙겨야 해?",
        description="사용자 메시지",
    )
    model: str = Field(default="gpt-4.1-mini-2025-04-14", description="모델 이름")
    session_id: Optional[str] = Field(default=None, description="채팅 세션 ID")


class ChatResponseDTO(BaseModel):
    message: str = Field(description="AI 응답 메시지")
    session_id: str = Field(description="채팅 세션 ID")


class ChatHistoryRequestDTO(BaseModel):
    session_id: str = Field(
        default="37f940be-fa4d-430a-b450-83a91fc9644d", description="채팅 세션 ID"
    )
    model: str = Field(default="gpt-4.1-mini-2025-04-14", description="모델 이름")
