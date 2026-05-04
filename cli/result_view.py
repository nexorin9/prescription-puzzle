"""
结果反馈界面
实现结果反馈界面：正确/错误判定、解析说明、得分变化、血量变化
"""
from typing import Optional
from .renderer import CLIRenderer, create_renderer


class ResultFeedback:
    """结果反馈界面"""

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """初始化结果反馈界面"""
        self.renderer = renderer or create_renderer()

    def display(self, is_correct: bool, message: str, explanation: str, score_change: int = 0, health_change: int = 0, is_game_over: bool = False, final_score: int = 0, completed: int = 0, total: int = 0, accuracy: float = 0):
        """
        显示结果反馈

        Args:
            is_correct: 是否正确
            message: 结果消息
            explanation: 解析说明
            score_change: 得分变化
            health_change: 生命值变化
            is_game_over: 是否游戏结束
            final_score: 最终得分
            completed: 已完成关卡数
            total: 总关卡数
            accuracy: 正确率
        """
        self._draw_result(is_correct, message, explanation, score_change, health_change, is_game_over, final_score, completed, total, accuracy)

    def _draw_result(self, is_correct: bool, message: str, explanation: str, score_change: int, health_change: int, is_game_over: bool, final_score: int = 0, completed: int = 0, total: int = 0, accuracy: float = 0):
        """绘制结果界面"""
        renderer = self.renderer
        renderer.clear_screen()

        if is_game_over:
            # 游戏结束界面
            self._draw_game_over(final_score, completed, total, accuracy)
            return

        y = 10

        # 结果标题
        if is_correct:
            renderer.draw_header(" ╔══════════════════════════════════╗ ", y - 2)
            renderer.draw_header(" ║      ✓ 回答正确！               ║ ", y - 1)
            renderer.draw_header(" ╚══════════════════════════════════╝ ", y)
            y += 2

            # 得分变化
            if score_change > 0:
                renderer.draw_text(f"+{score_change} 分", y, 10, highlight=True, color=5)
        else:
            renderer.draw_header(" ╔══════════════════════════════════╗ ", y - 2)
            renderer.draw_header(" ║      ✗ 回答错误                 ║ ", y - 1)
            renderer.draw_header(" ╚══════════════════════════════════╝ ", y)
            y += 2

            # 生命值变化
            if health_change < 0:
                renderer.draw_text(f"-{health_change} 条生命", y, 10, color=4)

        # 消息
        y += 2
        renderer.draw_text(message, y, 5)

        # 解析说明
        y += 2
        if explanation:
            renderer.draw_text("───────────────", y, 5, dim=True)
            y += 1
            renderer.draw_text("解析：", y, 5, highlight=True)
            y += 1

            # 解析说明换行
            max_width = renderer.width - 10
            words = explanation.split()
            line = ""
            for word in words:
                if len(line) + len(word) + 1 <= max_width:
                    line += word + " "
                else:
                    renderer.draw_text(line, y, 5)
                    y += 1
                    line = word + " "
            if line:
                renderer.draw_text(line, y, 5)

        # 提示
        y = renderer.height - 3
        renderer.draw_text("按 Enter 继续...", y, 5, dim=True)

        renderer.refresh()

    def _draw_game_over(self, final_score: int = 0, completed: int = 0, total: int = 0, accuracy: float = 0):
        """绘制游戏结束"""
        renderer = self.renderer

        renderer.draw_header(" ╔══════════════════════════════════╗ ", 8)
        renderer.draw_header(" ║        游 戏 结 束              ║ ", 9)
        renderer.draw_header(" ╚══════════════════════════════════╝ ", 10)

        y = 13
        renderer.draw_text(f"生命值耗尽，游戏结束", y, 8, dim=True)

        y += 2
        renderer.draw_text(f"最终得分：{final_score}", y, 8)

        y += 1
        renderer.draw_text(f"通关进度：{completed}/{total}", y, 8)

        y += 1
        renderer.draw_text(f"正确率：{accuracy*100:.1f}%", y, 8)

        y += 3
        renderer.draw_text("按 Enter 返回主菜单...", y, 8, dim=True)

        renderer.refresh()

    def run(self, is_correct: bool, message: str, explanation: str, score_change: int = 0, health_change: int = 0, is_game_over: bool = False, final_score: int = 0, completed: int = 0, total: int = 0, accuracy: float = 0) -> str:
        """
        运行结果反馈界面

        Args:
            is_correct: 是否正确
            message: 结果消息
            explanation: 解析说明
            score_change: 得分变化
            health_change: 生命值变化
            is_game_over: 是否游戏结束
            final_score: 最终得分
            completed: 已完成关卡数
            total: 总关卡数
            accuracy: 正确率

        Returns:
            "continue" 或 "menu"
        """
        self.display(is_correct, message, explanation, score_change, health_change, is_game_over, final_score, completed, total, accuracy)

        while True:
            key = self.renderer.get_ch()

            if key in [10, 13]:  # Enter
                return "continue"
            elif key == 27:  # Escape
                return "menu"


class ExplanationViewer:
    """解析说明查看器"""

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """初始化解析说明查看器"""
        self.renderer = renderer or create_renderer()

    def display(self, drug_name: str, explanation: str, level_info: dict):
        """
        显示解析说明

        Args:
            drug_name: 药品名称
            explanation: 解析说明
            level_info: 关卡信息
        """
        self._draw(level_info, drug_name, explanation)

    def _draw(self, level_info: dict, drug_name: str, explanation: str):
        """绘制解析说明"""
        renderer = self.renderer
        renderer.clear_screen()

        # 标题
        y = 3
        renderer.draw_header("═══════════ 互斥解析 ═══════════", y)

        y += 2
        renderer.draw_text(f"药品：{drug_name}", y, 5)

        y += 1
        renderer.draw_text(f"关卡：{level_info.get('title', '?')}", y, 5, dim=True)

        y += 2
        renderer.draw_text("───────────────", y, 5, dim=True)

        y += 1
        renderer.draw_text("解析：", y, 5, highlight=True)

        y += 1
        # 换行显示
        max_width = renderer.width - 10
        words = explanation.split()
        line = ""
        for word in words:
            if len(line) + len(word) + 1 <= max_width:
                line += word + " "
            else:
                renderer.draw_text(line, y, 5)
                y += 1
                line = word + " "
        if line:
            renderer.draw_text(line, y, 5)

        y = renderer.height - 3
        renderer.draw_text("按 Esc 返回", y, 5, dim=True)

        renderer.refresh()

    def run(self, drug_name: str, explanation: str, level_info: dict) -> str:
        """
        运行解析说明查看器

        Returns:
            "continue" 或 "menu"
        """
        self.display(drug_name, explanation, level_info)

        while True:
            key = self.renderer.get_ch()

            if key == 27:  # Escape
                return "menu"


def show_feedback(is_correct: bool, message: str, explanation: str, score_change: int = 0, health_change: int = 0, is_game_over: bool = False, final_score: int = 0, completed: int = 0, total: int = 0, accuracy: float = 0) -> str:
    """
    显示结果反馈

    Args:
        is_correct: 是否正确
        message: 结果消息
        explanation: 解析说明
        score_change: 得分变化
        health_change: 生命值变化
        is_game_over: 是否游戏结束
        final_score: 最终得分
        completed: 已完成关卡数
        total: 总关卡数
        accuracy: 正确率

    Returns:
        "continue" 或 "menu"
    """
    feedback = ResultFeedback()
    return feedback.run(is_correct, message, explanation, score_change, health_change, is_game_over, final_score, completed, total, accuracy)


def show_explanation(drug_name: str, explanation: str, level_info: dict) -> str:
    """
    显示解析说明

    Args:
        drug_name: 药品名称
        explanation: 解析说明
        level_info: 关卡信息

    Returns:
        "continue" 或 "menu"
    """
    viewer = ExplanationViewer()
    return viewer.run(drug_name, explanation, level_info)