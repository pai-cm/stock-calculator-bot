import asyncio
import concurrent.futures
from dependency_injector import containers, providers

from langgraph.graph.state import CompiledStateGraph

from src.agent.factory import AgentFactory
from src.agent.graph import create_langgraph_agent
from src.agent.service import AgentService

def create_agent_sync(model: str) -> CompiledStateGraph:
    """비동기 함수를 동기적으로 실행하는 래퍼"""
    try:
        # 이미 실행 중인 이벤트 루프가 있는지 확인
        asyncio.get_running_loop()
        # 새 스레드에서 실행
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(asyncio.run, create_langgraph_agent(model))
            return future.result()
    except RuntimeError:
        # 이벤트 루프가 없으면 직접 실행
        return asyncio.run(create_langgraph_agent(model))


class AgentContainer(containers.DeclarativeContainer):
    agent = providers.Resource(create_agent_sync, model="gpt-4.1-mini-2025-04-14")

    # agent_factory = providers.Singleton(AgentFactory)

    service = providers.Singleton(
        AgentService,
        agent=agent,
    )
