from dependency_injector.wiring import inject, Provide
from fastapi import Depends

from src.agent.factory import get_agent_factory
from src.agent.service import AgentService
from webapp.container import ApplicationContainer
from webapp.dto import ChatRequestDTO


@inject
def agent_service_dependency(
    request: ChatRequestDTO,
):
    """Factory 패턴을 사용하여 모델에 따라 AgentService를 반환합니다."""
    factory = get_agent_factory()

    # 지원하지 않는 모델인 경우 기본 모델 사용
    if not factory.is_supported_model(request.model):
        print(f"Unsupported model: {request.model}, using gpt-4.1-mini-2025-04-14 as default")
        return factory.get_service("gpt-4.1-mini-2025-04-14")

    return factory.get_service(request.model)


# @inject
# def agent_service_dependency(
#     service: AgentService = Depends(Provide[ApplicationContainer.agent_container.service]),
# ):
#     return service
