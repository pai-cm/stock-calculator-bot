from pydantic import Field
from pydantic_settings import BaseSettings


class AgentSettings(BaseSettings):
    DATABASE_URL: str = Field(
        default="postgresql://cmkim:cmkim@cm-postgres.cmp.paip.co.kr:443/postgres?sslmode=require",
        description="Agent State를 관리하는 DATABASE URL",
    )
