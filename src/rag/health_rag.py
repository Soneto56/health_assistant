"""健康知识库和 RAG 检索系统"""

import os
import logging
from typing import List, Tuple, Optional

import chromadb

logger = logging.getLogger(__name__)

DEFAULT_KNOWLEDGE_BASE = """
糖尿病预防
控制饮食，定期运动，监测血糖。
保持健康体重，限制饮酒。

高血压管理
低盐饮食，多吃蔬果，定期监测血压。
保持心理平衡，限制咖啡因。

健康减肥
均衡饮食结合运动，设定合理目标。
保证营养，避免极端节食。
"""


def load_health_knowledge_base(file_path: str = "data/HEALTH_KNOWLEDGE_BASE.txt") -> str:
    """从文件加载健康知识库内容"""
    try:
        if not os.path.exists(file_path):
            logger.warning(f"知识库文件 {file_path} 不存在，使用默认知识库")
            return DEFAULT_KNOWLEDGE_BASE

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()

        if not content:
            logger.warning("知识库文件为空，使用默认知识库")
            return DEFAULT_KNOWLEDGE_BASE

        logger.info(f"成功从 {file_path} 加载健康知识库")
        return content

    except Exception as e:
        logger.error(f"读取知识库文件失败: {e}，使用默认知识库")
        return DEFAULT_KNOWLEDGE_BASE


class HealthRAGSystem:
    """健康知识 RAG 系统"""

    def __init__(self, knowledge_text: Optional[str] = None):
        self.knowledge_text = knowledge_text or load_health_knowledge_base()
        self.db_client: Optional[chromadb.Client] = None
        self.collection = None
        self._setup_vector_database()

    def _setup_vector_database(self) -> None:
        try:
            self.db_client = chromadb.Client()
            documents, document_ids = self._chunk_documents()

            self.collection = self.db_client.get_or_create_collection(
                name="health_knowledge_rag"
            )

            self.collection.add(
                documents=documents,
                ids=document_ids,
            )

            logger.info(f"健康知识库初始化完成，共 {len(documents)} 条知识")

        except Exception as e:
            logger.error(f"向量数据库初始化失败: {e}")

    def _chunk_documents(self) -> Tuple[List[str], List[str]]:
        sections = self.knowledge_text.strip().split('\n\n')
        documents = []
        document_ids = []

        for i, section in enumerate(sections):
            if section.strip():
                lines = section.strip().split('\n')
                if len(lines) >= 2:
                    documents.append(section.strip())
                    document_ids.append(f"health_knowledge_{i}")

        return documents, document_ids

    def retrieve_health_knowledge(self, query: str, k: int = 3) -> str:
        try:
            if self.collection is None:
                return "知识库未正确初始化"

            results = self.collection.query(
                query_texts=[query],
                n_results=min(k, 5),
            )

            retrieved_documents = results['documents'][0] if results['documents'] else []

            if not retrieved_documents:
                return "未找到相关健康知识"

            context = "相关健康知识：\n\n"
            for i, doc in enumerate(retrieved_documents, 1):
                context += f"{i}. {doc}\n\n"

            return context

        except Exception as e:
            logger.error(f"知识检索失败: {e}")
            return f"知识检索失败: {e}"