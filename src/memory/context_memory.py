"""上下文会话记忆 - 存储当前对话的完整历史"""

from typing import List


class ContextMemory:
    """上下文会话记忆"""

    def __init__(self):
        self.prompt_history: List[str] = []

    def add(self, content: str) -> None:
        self.prompt_history.append(content)

    def get_all(self) -> List[str]:
        return self.prompt_history

    def get_context(self) -> str:
        return "\n".join(self.prompt_history)

    def clear(self) -> None:
        self.prompt_history = []

    def get_summary(self) -> str:
        return f"当前会话包含 {len(self.prompt_history)} 条记录"