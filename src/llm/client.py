"""LLM 客户端模块 - 兼容 OpenAI 接口"""

import logging
from typing import Optional

from openai import OpenAI, AuthenticationError

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """LLM 调用异常"""
    pass


class LLMAuthenticationError(LLMError):
    """LLM 认证失败异常"""
    pass


class LLMClient:
    """兼容 OpenAI 接口的 LLM 客户端"""

    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.client: Optional[OpenAI] = None
        self._initialize()

    def _initialize(self) -> None:
        """初始化 OpenAI 客户端"""
        if not self.api_key:
            raise ValueError("API key 不能为空，请设置 HEALTH_ASSISTANT_API_KEY 环境变量")
        if not self.base_url:
            raise ValueError("Base URL 不能为空")
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate(self, prompt: str, system_prompt: str, temperature: float = 0.7) -> str:
        """调用 LLM API 生成回应

        Raises:
            LLMAuthenticationError: API 密钥无效或过期
            LLMError: 其他 LLM 调用错误
        """
        if self.client is None:
            raise LLMError("LLM 客户端未正确初始化")

        logger.info("正在调用大语言模型...")
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ]

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except AuthenticationError as e:
            logger.error(f"API 认证失败: {e}")
            raise LLMAuthenticationError(
                f"API 密钥无效或已过期，请前往 DeepSeek 平台获取新的 API Key 并更新 .env 文件。\n"
                f"原始错误: {e}"
            ) from e
        except Exception as e:
            logger.error(f"调用语言模型服务时出错: {e}")
            raise LLMError(f"调用语言模型服务时出错: {e}") from e