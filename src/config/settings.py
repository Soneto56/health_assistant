"""配置管理模块 - 从环境变量加载配置"""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    """LLM 客户端配置"""
    api_key: str = field(default_factory=lambda: os.getenv("HEALTH_ASSISTANT_API_KEY", ""))
    base_url: str = field(default_factory=lambda: os.getenv("HEALTH_ASSISTANT_BASE_URL", "https://api.deepseek.com"))
    model: str = field(default_factory=lambda: os.getenv("HEALTH_ASSISTANT_MODEL", "deepseek-chat"))


@dataclass
class MemoryConfig:
    """记忆系统配置"""
    short_term_capacity: int = field(default_factory=lambda: int(os.getenv("HEALTH_ASSISTANT_SHORT_TERM_CAPACITY", "50")))
    long_term_min_importance: float = field(default_factory=lambda: float(os.getenv("HEALTH_ASSISTANT_LONG_TERM_MIN_IMPORTANCE", "0.8")))
    short_term_storage_path: str = "data/memories/short_term_memory.json"
    long_term_storage_path: str = "data/memories/long_term_memory.json"


@dataclass
class AgentConfig:
    """Agent 配置"""
    max_iterations: int = field(default_factory=lambda: int(os.getenv("HEALTH_ASSISTANT_MAX_ITERATIONS", "5")))
    knowledge_base_path: str = "data/HEALTH_KNOWLEDGE_BASE.txt"


@dataclass
class AppConfig:
    """应用总配置"""
    llm: LLMConfig = field(default_factory=LLMConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)


def get_config() -> AppConfig:
    """获取应用配置单例"""
    return AppConfig()