"""
主菜单界面
实现主菜单界面：开始游戏、继续游戏、规则说明、排行榜、退出
"""
import sys
from typing import Optional, Callable
from .renderer import CLIRenderer, create_renderer
from .input import InputHandler, MenuNavigator


class MainMenu:
    """主菜单"""

    MENU_ITEMS = [
        "开始新游戏",
        "继续游戏",
        "规则说明",
        "排行榜",
        "退出"
    ]

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """
        初始化主菜单

        Args:
            renderer: 渲染器实例
        """
        self.renderer = renderer or create_renderer()
        self.input_handler = InputHandler()
        self.input_handler.set_items(len(self.MENU_ITEMS))
        self.selected_index = 0

    def display(self):
        """显示主菜单"""
        self._draw_menu()

    def _draw_menu(self):
        """绘制菜单"""
        renderer = self.renderer
        renderer.clear_screen()

        # 标题
        renderer.draw_header("╔══════════════════════════════════════════╗", 3)
        renderer.draw_header("║    处方合规套装谜题器 (Prescription Puzzle)    ║", 4)
        renderer.draw_header("║         药品互斥学习与训练系统             ║", 5)
        renderer.draw_header("╚══════════════════════════════════════════╝", 6)

        # 副标题
        y = 8
        renderer.draw_text("在游戏中学习药品互斥规则", y, 5, dim=True)

        # 菜单项
        y = 11
        for i, item in enumerate(self.MENU_ITEMS):
            prefix = "▶ " if i == self.selected_index else "  "
            highlight = i == self.selected_index
            renderer.draw_text(f"{prefix}[{i + 1}] {item}", y + i, 8, highlight=highlight)

        # 底部提示
        y = self.renderer.height - 4
        renderer.draw_text("使用 ↑↓ 选择，Enter 确认，Esc 退出", y, 5, dim=True)
        renderer.draw_text("提示：在「集换式卡组构建模式」中为药品分类", y + 1, 5, dim=True)

        renderer.refresh()

    def run(self) -> int:
        """
        运行主菜单

        Returns:
            选择的菜单项索引（0-4），-1 表示退出
        """
        self.display()

        while True:
            key = self.renderer.get_ch()
            action = self.input_handler.handle_navigation(key)

            if action == 'up':
                if self.selected_index > 0:
                    self.selected_index -= 1
                self._draw_menu()
            elif action == 'down':
                if self.selected_index < len(self.MENU_ITEMS) - 1:
                    self.selected_index += 1
                self._draw_menu()
            elif action == 'enter':
                return self.selected_index
            elif action == 'escape':
                return -1

            # 数字键快速选择
            if 49 <= key <= 54:  # 1-6
                idx = key - 49
                if idx < len(self.MENU_ITEMS):
                    return idx

    def _on_select(self, index: int):
        """选择回调"""
        self.selected_index = index


class RulesViewer:
    """规则说明查看器"""

    RULES_CONTENT = """
╔══════════════════════════════════════════════════════════╗
║                    药品互斥规则说明                        ║
╚══════════════════════════════════════════════════════════╝

【游戏目标】
玩家需要在每个关卡中，判断哪些药品可以添加到同一处方，
哪些药品与当前处方存在互斥或禁忌。

【互斥类型】
1. 药理作用互斥 - 两药作用于同一靶点或产生相反作用
2. 代谢相互作用 - 影响药物吸收、分布、代谢、排泄
3. 不良反应叠加 - 联用增加毒性或严重不良反应风险
4. 治疗方案冲突 - 联用影响治疗效果

【风险等级】
⚠ 高风险：联用可能危及生命或导致严重不良反应
⚡ 中风险：联用可能增加不良反应或影响疗效
○ 低风险：联用需谨慎但并非绝对禁忌

【计分规则】
- 正确判断：+10~30分（根据关卡难度）
- 错误回答：-1条生命值
- 生命值耗尽：游戏结束

【难度递进】
- 简单：常见药品、单一互斥关系
- 普通：门特/慢病用药、多重用药情境
- 困难：复杂患者、多种互斥关系组合
- 极难：终末期肾病、器官移植等特殊患者

【学习提示】
1. 注意同类药物叠加风险
2. 注意电解质紊乱风险
3. 注意血药浓度监测
4. 注意肝肾功能影响

按 Esc 返回主菜单
""".strip()

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """
        初始化规则查看器

        Args:
            renderer: 渲染器实例
        """
        self.renderer = renderer or create_renderer()
        self.scroll_offset = 0
        self.max_lines = 30

    def display(self):
        """显示规则说明"""
        self._draw_rules()

    def _draw_rules(self):
        """绘制规则说明"""
        renderer = self.renderer
        renderer.clear_screen()

        lines = self.RULES_CONTENT.split('\n')
        visible_lines = lines[self.scroll_offset:self.scroll_offset + self.max_lines]

        y = 2
        for line in visible_lines:
            renderer.draw_text(line, y, 2, dim=('═' not in line and '║' not in line))
            y += 1

        # 滚动提示
        if self.scroll_offset > 0:
            renderer.draw_text("▲ 向上", 2, 70, dim=True)
        if self.scroll_offset + self.max_lines < len(lines):
            renderer.draw_text("▼ 向下", self.renderer.height - 3, 70, dim=True)

        renderer.draw_text("按 Esc 返回", self.renderer.height - 2, 5, dim=True)
        renderer.refresh()

    def run(self):
        """运行规则查看器"""
        self.display()

        while True:
            key = self.renderer.get_ch()

            if key == 27:  # Esc
                break
            elif key == 259:  # Up
                if self.scroll_offset > 0:
                    self.scroll_offset -= 1
                self._draw_rules()
            elif key == 258:  # Down
                lines = self.RULES_CONTENT.split('\n')
                if self.scroll_offset + self.max_lines < len(lines):
                    self.scroll_offset += 1
                self._draw_rules()


class LeaderboardViewer:
    """排行榜查看器"""

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """
        初始化排行榜查看器

        Args:
            renderer: 渲染器实例
        """
        self.renderer = renderer or create_renderer()

    def display(self, scores: list = None):
        """
        显示排行榜

        Args:
            scores: 分数列表，每项为 (name, score, date) 元组
        """
        self._draw_leaderboard(scores or [])

    def _draw_leaderboard(self, scores: list):
        """绘制排行榜"""
        renderer = self.renderer
        renderer.clear_screen()

        # 标题
        renderer.draw_header("╔════════════════════════════════╗", 5)
        renderer.draw_header("║          排行榜 (Top 10)        ║", 6)
        renderer.draw_header("╚════════════════════════════════╝", 7)

        y = 10
        if not scores:
            renderer.draw_text("暂无记录", y, 10, dim=True)
        else:
            for i, (name, score, date) in enumerate(scores[:10], 1):
                rank_icon = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
                renderer.draw_text(f"{rank_icon} {name}: {score} 分 ({date})", y + i - 1, 8)

        renderer.draw_text("按 Esc 返回主菜单", self.renderer.height - 2, 5, dim=True)
        renderer.refresh()

    def run(self, scores: list = None):
        """
        运行排行榜查看器

        Args:
            scores: 分数列表
        """
        self.display(scores)

        while True:
            key = self.renderer.get_ch()

            if key == 27:  # Esc
                break


def show_main_menu() -> int:
    """
    显示主菜单并返回选择结果

    Returns:
        选择的菜单项索引
    """
    menu = MainMenu()
    return menu.run()


def show_rules():
    """显示规则说明"""
    viewer = RulesViewer()
    viewer.run()


def show_leaderboard(scores: list = None):
    """
    显示排行榜

    Args:
        scores: 分数列表
    """
    viewer = LeaderboardViewer()
    viewer.run(scores)