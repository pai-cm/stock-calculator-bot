from typing import Dict

from langgraph.graph.state import CompiledStateGraph

from src.agent.graph import create_langgraph_agent
from src.agent.service import AgentService


class AgentFactory:
    """모델에 따라 Agent를 생성하는 팩토리 클래스"""

    def __init__(self):
        self._agent_cache: Dict[str, CompiledStateGraph] = {}
        self._service_cache: Dict[str, AgentService] = {}

    def get_agent(self, model: str) -> CompiledStateGraph:
        """모델에 해당하는 Agent를 반환하거나 생성합니다."""
        if model not in self._agent_cache:
            # 비동기 함수를 동기적으로 실행
            import asyncio
            import concurrent.futures

            try:
                # 이미 실행 중인 이벤트 루프가 있는지 확인
                asyncio.get_running_loop()
                # 새 스레드에서 실행
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, create_langgraph_agent(model))
                    self._agent_cache[model] = future.result()
            except RuntimeError:
                # 이벤트 루프가 없으면 직접 실행
                self._agent_cache[model] = asyncio.run(create_langgraph_agent(model))

        return self._agent_cache[model]

    def get_service(self, model: str) -> AgentService:
        """모델에 해당하는 AgentService를 반환하거나 생성합니다."""
        if model not in self._service_cache:
            agent = self.get_agent(model)
            self._service_cache[model] = AgentService(agent)

        return self._service_cache[model]

    def get_supported_models(self) -> list[str]:
        """지원하는 모델 목록을 반환합니다."""
        # return ["solar-pro2", "solar-pro", "solar-mini"]
        return ["gpt-4o-mini", "gpt-4-turbo", "gpt-4.1-mini-2025-04-14"]

    def is_supported_model(self, model: str) -> bool:
        """모델이 지원되는지 확인합니다."""
        return model in self.get_supported_models()


# 싱글톤 인스턴스
_agent_factory = AgentFactory()


def get_agent_factory() -> AgentFactory:
    """Agent Factory 인스턴스를 반환합니다."""
    return _agent_factory
