"""CLI模块

包含命令行界面相关组件：
- renderer: 渲染器
- input: 输入处理器
- main_menu: 主菜单
- level_view: 关卡界面
- result_view: 结果反馈
"""
from .renderer import CLIRenderer, create_renderer
from .input import InputHandler
from .main_menu import MainMenu, RulesViewer, LeaderboardViewer, show_main_menu, show_rules, show_leaderboard
from .level_view import LevelInterface, CardBuildInterface, show_level, show_card_build
from .result_view import ResultFeedback, ExplanationViewer, show_feedback, show_explanation

__all__ = [
    "CLIRenderer",
    "create_renderer",
    "InputHandler",
    "MainMenu",
    "RulesViewer",
    "LeaderboardViewer",
    "show_main_menu",
    "show_rules",
    "show_leaderboard",
    "LevelInterface",
    "CardBuildInterface",
    "show_level",
    "show_card_build",
    "ResultFeedback",
    "ExplanationViewer",
    "show_feedback",
    "show_explanation",
]