"""智能健康助手 Agent"""

import logging
import re
from typing import Dict, Any, List, Callable, Optional

from src.config import AppConfig, get_config
from src.llm import LLMClient, LLMError, LLMAuthenticationError
from src.memory import ContextMemory, ShortTermMemory, LongTermMemory
from src.rag import HealthRAGSystem
from src.tools import get_health_news, calculate_bmi
from src.agent.prompts import AGENT_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class HealthAssistantAgent:
    """智能健康管理助手"""

    def __init__(self, config: Optional[AppConfig] = None):
        self.config = config or get_config()
        self.rag_system = HealthRAGSystem()
        self.context_memory = ContextMemory()
        self.short_term_memory = ShortTermMemory(
            capacity=self.config.memory.short_term_capacity,
            storage_path=self.config.memory.short_term_storage_path,
        )
        self.long_term_memory = LongTermMemory(
            storage_path=self.config.memory.long_term_storage_path,
            min_importance=self.config.memory.long_term_min_importance,
        )

        self.available_tools: Dict[str, Callable] = {
            "get_health_news": get_health_news,
            "calculate_bmi": calculate_bmi,
            "retrieve_health_knowledge": self.rag_system.retrieve_health_knowledge,
            "search_memory": self._search_memory,
            "save_memory": self._save_memory,
        }

        self.llm = LLMClient(
            model=self.config.llm.model,
            api_key=self.config.llm.api_key,
            base_url=self.config.llm.base_url,
        )

        self.conversation_history: List[str] = []
        self.max_iterations = self.config.agent.max_iterations
        self._setup_logging()

    def _setup_logging(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('health_assistant.log', encoding='utf-8'),
                logging.StreamHandler(),
            ],
        )
        logger.info("健康管理助手初始化完成")

    def _search_memory(self, keyword: str) -> str:
        short_results = self.short_term_memory.search(keyword, top_k=3)
        long_results = self.long_term_memory.search(keyword, limit=3)

        result_parts = ["记忆搜索结果：\n"]

        if short_results:
            result_parts.append("📝 短期记忆：")
            for i, mem in enumerate(short_results, 1):
                result_parts.append(f"{i}. [{mem['time']}] {mem['content']}")

        if long_results:
            result_parts.append("\n🔮 长期记忆：")
            for i, mem in enumerate(long_results, 1):
                result_parts.append(f"{i}. [{mem['time']}] {mem['content']} (标签: {mem.get('tags', [])})")

        if not short_results and not long_results:
            return "未找到相关记忆信息"

        return "\n".join(result_parts)

    def _save_memory(self, content: str, importance: float = 0.5, tags: Optional[List[str]] = None) -> str:
        if importance >= self.config.memory.long_term_min_importance:
            self.long_term_memory.add(content, importance, tags=tags)
            return f"已保存到长期记忆: {content}"
        else:
            self.short_term_memory.add(content, importance, memory_type="health_data")
            return f"已保存到短期记忆: {content}"

    def _parse_action(self, action_str: str) -> Optional[Dict[str, Any]]:
        """解析工具调用字符串"""
        tool_match = re.search(r"(\w+)\((.*)\)", action_str)
        if not tool_match:
            return None

        tool_name = tool_match.group(1)
        args_str = tool_match.group(2)

        kwargs: Dict[str, Any] = {}
        args_list = re.findall(r'(\w+)\s*=\s*(?:"([^"]*)"|([^\s,]+))', args_str)
        for key, val1, val2 in args_list:
            kwargs[key] = val1 if val1 else val2

        for key in ('weight', 'height', 'importance'):
            if key in kwargs:
                try:
                    kwargs[key] = float(kwargs[key])
                except (ValueError, TypeError):
                    kwargs[key] = 0.0

        if 'tags' in kwargs and isinstance(kwargs['tags'], str):
            kwargs['tags'] = [t.strip() for t in kwargs['tags'].split(',') if t.strip()]

        return {"tool_name": tool_name, "kwargs": kwargs}

    def _execute_tool(self, tool_name: str, kwargs: Dict[str, Any]) -> str:
        """执行工具调用"""
        logger.info(f"调用工具: {tool_name}, 参数: {kwargs}")

        try:
            observation = self.available_tools[tool_name](**kwargs)

            if tool_name == "calculate_bmi":
                self.short_term_memory.add(
                    f"BMI结果: {observation}",
                    importance=0.9,
                    memory_type="health_data",
                )
            return str(observation)
        except Exception as e:
            error_msg = f"错误: 工具调用异常 - {e}"
            logger.error(error_msg)
            return error_msg

    def run(self, user_input: str) -> str:
        """运行健康管理助手的主函数"""
        logger.info(f"用户请求: {user_input}")
        print(f"👤 用户输入: {user_input}")
        print("=" * 60)

        self.context_memory.add(f"用户: {user_input}")

        health_keywords = ["体重", "身高", "bmi", "血压", "血糖"]
        if any(kw in user_input.lower() for kw in health_keywords):
            self.short_term_memory.add(
                f"用户查询: {user_input}",
                importance=0.7,
                memory_type="health_query",
            )

        self.conversation_history = [
            f"记忆摘要: {self.short_term_memory.get_summary()}",
            f"用户请求: {user_input}",
        ]

        for i in range(self.max_iterations):
            print(f"--- 循环 {i + 1} ---")

            full_prompt = "\n".join(self.conversation_history)
            try:
                llm_output = self.llm.generate(full_prompt, AGENT_SYSTEM_PROMPT)
            except LLMAuthenticationError as e:
                logger.error(f"LLM 认证失败: {e}")
                return (
                    f"❌ API 密钥无效或已过期。\n\n"
                    f"请按以下步骤修复：\n"
                    f"1. 前往 https://platform.deepseek.com 获取新的 API Key\n"
                    f"2. 打开项目根目录下的 .env 文件\n"
                    f"3. 将 HEALTH_ASSISTANT_API_KEY 的值替换为新的 Key\n"
                    f"4. 重新运行程序\n\n"
                    f"详细错误: {e}"
                )
            except LLMError as e:
                logger.error(f"LLM 调用失败: {e}")
                return f"❌ 调用 AI 服务失败: {e}\n\n请检查网络连接和 API 配置后重试。"

            self.context_memory.add(f"助手: {llm_output}")

            match = re.search(
                r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)',
                llm_output,
                re.DOTALL,
            )
            if match:
                llm_output = match.group(1).strip()

            print(f"模型输出:\n{llm_output}")
            logger.info(f"模型输出: {llm_output}")
            self.conversation_history.append(llm_output)

            action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
            if not action_match:
                logger.warning("解析错误: 模型输出中未找到 Action")
                break

            action_str = action_match.group(1).strip()

            if action_str.startswith("finish"):
                final_answer_match = re.search(r'finish\(answer="(.*)"\)', action_str, re.DOTALL)
                if final_answer_match:
                    final_answer = final_answer_match.group(1)

                    self.short_term_memory.add(
                        f"回答: {final_answer}",
                        importance=0.6,
                        memory_type="response",
                    )

                    advice_keywords = ["建议", "注意", "必须", "应该"]
                    if any(kw in final_answer.lower() for kw in advice_keywords):
                        self.long_term_memory.add(
                            f"重要健康建议: {final_answer}",
                            importance=0.8,
                            tags=["advice"],
                        )

                    print("✅ 任务完成!")
                    return final_answer
                else:
                    logger.warning("解析错误: finish 格式不正确")
                    break

            parsed = self._parse_action(action_str)
            if parsed is None:
                logger.warning(f"解析错误: 无法解析工具调用 - {action_str}")
                break

            tool_name = parsed["tool_name"]
            kwargs = parsed["kwargs"]

            if tool_name not in self.available_tools:
                observation = f"错误: 未定义的工具 '{tool_name}'"
            else:
                print(f"🛠️ 调用工具: {tool_name}, 参数: {kwargs}")
                observation = self._execute_tool(tool_name, kwargs)

            observation_str = f"Observation: {observation}"
            print(f"📊 工具返回:\n{observation}")
            print("=" * 60)
            logger.info(f"工具返回: {observation}")
            self.conversation_history.append(observation_str)

        return "⚠️ 任务未完成，已达到最大循环次数"