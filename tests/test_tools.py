"""工具函数测试"""

import pytest
from src.tools.health_tools import calculate_bmi, get_health_news


class TestCalculateBMI:
    """BMI 计算测试"""

    def test_normal_weight(self):
        result = calculate_bmi(70, 175)
        assert "正常体重" in result
        assert "BMI指数: 22.9" in result

    def test_underweight(self):
        result = calculate_bmi(45, 170)
        assert "体重过轻" in result

    def test_overweight(self):
        result = calculate_bmi(78, 175)
        assert "超重" in result

    def test_obese_class1(self):
        result = calculate_bmi(85, 170)
        assert "肥胖（I级）" in result

    def test_obese_severe(self):
        result = calculate_bmi(120, 170)
        assert "重度肥胖" in result

    def test_height_in_meters(self):
        result = calculate_bmi(70, 1.75)
        assert "正常体重" in result
        assert "BMI指数: 22.9" in result

    def test_invalid_weight_zero(self):
        result = calculate_bmi(0, 170)
        assert "错误" in result

    def test_invalid_weight_negative(self):
        result = calculate_bmi(-10, 170)
        assert "错误" in result


class TestGetHealthNews:
    """健康资讯测试"""

    def test_diabetes_news(self):
        result = get_health_news("糖尿病")
        assert "糖尿病" in result or "血糖" in result

    def test_unknown_topic(self):
        result = get_health_news("未知主题")
        assert "共找到" in result

    def test_case_insensitive(self):
        result = get_health_news("减肥")
        assert "减肥" in result or "减重" in result