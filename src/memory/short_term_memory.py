"""短期记忆 - 存储最近N轮对话的关键信息（支持持久化）"""

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class ShortTermMemory:
    """短期记忆"""

    def __init__(self, capacity: int = 50, storage_path: str = "data/memories/short_term_memory.json"):
        self.capacity = capacity
        self.storage_path = storage_path
        self.memories: List[Dict[str, Any]] = self._load_from_file()

    def _ensure_dir(self) -> None:
        """确保存储目录存在"""
        dir_path = os.path.dirname(self.storage_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

    def _load_from_file(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    logger.info(f"从文件加载了 {len(data)} 条短期记忆")
                    return data
            except Exception as e:
                logger.error(f"加载短期记忆失败: {e}")
        return []

    def _save_to_file(self) -> None:
        self._ensure_dir()
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存短期记忆失败: {e}")

    @staticmethod
    def _calculate_score(memory: Dict[str, Any]) -> float:
        importance_score = memory.get('importance', 0.5)
        time_obj = datetime.fromisoformat(memory['time'])
        now = datetime.now()
        time_diff = (now - time_obj).total_seconds()
        time_score = max(0, 1 - time_diff / (24 * 3600))
        return importance_score * 0.7 + time_score * 0.3

    def add(self, content: str, importance: float = 0.5, memory_type: str = "general") -> None:
        memory: Dict[str, Any] = {
            'content': content,
            'time': datetime.now().isoformat(),
            'importance': importance,
            'type': memory_type,
        }
        self.memories.append(memory)

        if len(self.memories) > self.capacity:
            for mem in self.memories:
                mem['score'] = self._calculate_score(mem)
            self.memories.sort(key=lambda x: x.get('score', 0))
            removed = self.memories.pop(0)
            for mem in self.memories:
                mem.pop('score', None)
            logger.info(f"短期记忆容量已满({self.capacity}条)，淘汰: {removed['content']}")

        self._save_to_file()
        logger.info(f"添加短期记忆 [{memory_type}]: {content}(重要性:{importance})")

    def search(self, keyword: str, top_k: int = 3) -> List[Dict[str, Any]]:
        matching = [mem for mem in self.memories if keyword.lower() in mem['content'].lower()]
        matching.sort(key=lambda x: (x.get('importance', 0), x['time']), reverse=True)
        return matching[:top_k]

    def get_recent(self, n: int = 5) -> List[Dict[str, Any]]:
        return sorted(self.memories, key=lambda x: x['time'], reverse=True)[:n]

    def clear(self) -> None:
        self.memories = []
        self._save_to_file()
        logger.info("已清空所有短期记忆")

    def get_summary(self) -> str:
        if not self.memories:
            return "暂无短期记忆"

        summary = f"共有 {len(self.memories)}/{self.capacity} 条短期记忆:\n"
        for i, mem in enumerate(self.memories[:5]):
            summary += f"  {i + 1}. [{mem['time']}] {mem['content']}\n"
        return summary