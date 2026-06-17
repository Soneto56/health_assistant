"""长期记忆 - 持久化存储重要知识"""

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class LongTermMemory:
    """长期记忆"""

    def __init__(self, storage_path: str = "data/memories/long_term_memory.json", min_importance: float = 0.8):
        self.storage_path = storage_path
        self.min_importance = min_importance
        self.memories: List[Dict[str, Any]] = self._load_from_file()

    def _ensure_dir(self) -> None:
        dir_path = os.path.dirname(self.storage_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

    def _load_from_file(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    logger.info(f"从文件加载了 {len(data)} 条长期记忆")
                    return data
            except Exception as e:
                logger.error(f"加载长期记忆失败: {e}")
        return []

    def _save_to_file(self) -> None:
        self._ensure_dir()
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存长期记忆失败: {e}")

    def add(self, content: str, importance: float, tags: Optional[List[str]] = None, metadata: Optional[Dict[str, Any]] = None) -> bool:
        if importance < self.min_importance:
            logger.debug(f"重要性{importance}低于阈值{self.min_importance}，未保存")
            return False

        memory: Dict[str, Any] = {
            'content': content,
            'time': datetime.now().isoformat(),
            'importance': importance,
            'tags': tags or [],
            'metadata': metadata or {},
        }
        self.memories.append(memory)
        self._save_to_file()

        logger.info(f"添加长期记忆: {content} 标签:{memory['tags']} (重要性:{importance})")
        return True

    def search(self, keyword: Optional[str] = None, tag: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        results = self.memories

        if keyword:
            results = [mem for mem in results if keyword.lower() in mem['content'].lower()]

        if tag:
            results = [mem for mem in results if tag in mem.get('tags', [])]

        return sorted(results, key=lambda x: x['time'], reverse=True)[:limit]

    def clear(self) -> None:
        self.memories = []
        self._save_to_file()
        logger.info("已清空所有长期记忆")

    def get_summary(self) -> str:
        if not self.memories:
            return "暂无长期记忆"

        tag_counts: Dict[str, int] = {}
        for mem in self.memories:
            for tag in mem.get('tags', []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        summary = f"共有 {len(self.memories)} 条长期记忆\n"
        summary += f"标签统计: {tag_counts}\n最近5条:\n"

        recent = sorted(self.memories, key=lambda x: x['time'], reverse=True)[:5]
        for i, mem in enumerate(recent):
            summary += f"  {i + 1}. [{mem.get('tags', [])}] {mem['content']}\n"

        return summary