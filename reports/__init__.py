"""报表模块

包含学习报告生成器
"""
from .generator import LearningReportGenerator, generate_learning_report, get_learning_report

__all__ = [
    "LearningReportGenerator",
    "generate_learning_report",
    "get_learning_report",
]