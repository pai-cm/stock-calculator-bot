import logging

from dependency_injector import containers, providers

from src.agent.container import AgentContainer
from src.database.container import DatabaseContainer

logger = logging.getLogger(__name__)


class ApplicationContainer(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["webapp"])
    database = providers.Container(DatabaseContainer)
    agent_container = providers.Container(AgentContainer)


def create_container() -> ApplicationContainer:
    container = ApplicationContainer()

    # 먼저 리소스 초기화 (로거 포함)
    container.init_resources()
    return container
