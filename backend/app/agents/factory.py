from __future__ import annotations

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from app.core.settings import settings


def create_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.agent_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        temperature=0,
        timeout=settings.agent_request_timeout_seconds,
    )


def build_agent(*, system_prompt: str, tools: list, response_format=None, name: str | None = None):
    model = create_llm()
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=system_prompt,
        response_format=response_format,
        name=name,
    )
