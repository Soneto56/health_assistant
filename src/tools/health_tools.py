"""健康工具函数"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

HEALTH_NEWS_DATA: Dict[str, List[str]] = {
    "糖尿病": [
        "最新研究表明：定期运动和低糖饮食可有效预防2型糖尿病",
        "专家建议：糖尿病患者应定期监测血糖，保持健康体重",
    ],
    "心脏健康": [
        "心脏健康新发现：每周150分钟有氧运动可显著降低心脏病风险",
        "营养师推荐：地中海饮食对心脏健康有益",
    ],
    "减肥": [
        "科学减肥：均衡饮食结合运动是最有效的减重方式",
        "专家提醒：快速减肥可能对健康造成负面影响",
    ],
    "运动": [
        "运动指南：成年人每周应进行至少150分钟中等强度运动",
        "研究证实：力量训练有助于提高基础代谢率",
    ],
    "睡眠": [
        "睡眠研究：成年人每晚需要7-9小时高质量睡眠",
        "专家建议：保持规律作息有助于改善睡眠质量",
    ],
    "血压": [
        "血压管理：定期监测血压，及时发现异常",
        "饮食建议：低盐饮食有助于控制血压",
    ],
}

DEFAULT_HEALTH_TIPS = [
    "保持均衡饮食：多吃蔬菜水果，适量蛋白质，控制油盐糖摄入",
    "坚持适量运动：每周至少150分钟中等强度有氧运动",
    "保证充足睡眠：每晚7-9小时高质量睡眠",
]


def get_health_news(topic: str) -> str:
    """获取指定主题的健康资讯"""
    related_topics: List[str] = []

    for key in HEALTH_NEWS_DATA:
        if topic.lower() in key.lower() or key.lower() in topic.lower():
            related_topics.extend(HEALTH_NEWS_DATA[key])

    if not related_topics:
        related_topics = list(DEFAULT_HEALTH_TIPS)

    result = f"关于'{topic}'的健康资讯：\n\n"
    for i, news in enumerate(related_topics[:5], 1):
        result += f"{i}. {news}\n"

    result += f"\n共找到{len(related_topics)}条相关资讯。"
    return result


def calculate_bmi(weight: float, height: float) -> str:
    """计算BMI指数并提供健康建议"""
    try:
        if weight <= 0 or height <= 0 or weight > 300 or height > 250:
            return "错误：体重和身高必须是合理的正数。"

        if height >= 100:
            height_m = height / 100
        else:
            height_m = height

        bmi = round(weight / (height_m * height_m), 1)

        if bmi < 18.5:
            category, advice, risk = "体重过轻", "建议增加营养摄入，多吃富含蛋白质的食物", "健康风险中等"
        elif 18.5 <= bmi < 24:
            category, advice, risk = "正常体重", "恭喜！保持健康的生活方式", "健康风险较低"
        elif 24 <= bmi < 28:
            category, advice, risk = "超重", "建议控制饮食，增加有氧运动", "健康风险中等"
        elif 28 <= bmi < 32:
            category, advice, risk = "肥胖（I级）", "建议咨询专业医生，制定科学的减重计划", "健康风险较高"
        else:
            category, advice, risk = "重度肥胖", "急需专业医疗干预，请立即咨询医生", "健康风险极高"

        result = (
            f"📊 BMI健康分析报告：\n\n"
            f"基本信息：\n"
            f"├ 体重: {weight} kg\n"
            f"├ 身高: {height / 100 if height >= 100 else height} m\n"
            f"├ BMI指数: {bmi}\n"
            f"├ 体重分类: {category}\n"
            f"└ 健康风险: {risk}\n\n"
            f"📋 健康建议：\n"
            f"{advice}"
        )

        return result

    except Exception as e:
        logger.error(f"计算BMI时出错: {e}")
        return f"错误：计算BMI时出现问题 - {e}"