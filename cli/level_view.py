"""
关卡游戏界面
实现关卡游戏界面：显示患者诊断、已选药品、可选药品列表、计时器、得分
"""
import time
from typing import Optional, Callable
from .renderer import CLIRenderer, create_renderer
from .input import InputHandler
from game.level import Level


class LevelInterface:
    """关卡界面"""

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """
        初始化关卡界面

        Args:
            renderer: 渲染器实例
        """
        self.renderer = renderer or create_renderer()
        self.input_handler = InputHandler()
        self.selected_index = 0
        self.start_time = 0
        self.time_limit = 60

    def display_level(self, level: Level, score: int, health: int, max_health: int):
        """
        显示关卡信息

        Args:
            level: Level对象
            score: 当前得分
            health: 当前生命值
            max_health: 最大生命值
        """
        self._draw_level(level, score, health, max_health)

    def _draw_level(self, level: Level, score: int, health: int, max_health: int):
        """绘制关卡界面"""
        renderer = self.renderer
        renderer.clear_screen()

        # 使用诊断情境展示
        level_data = {
            'patient': {
                'age': level.patient.age,
                'gender': level.patient.gender,
                'diagnosis': level.patient.diagnosis,
                'chief_complaint': level.patient.chief_complaint,
                'past_history': level.patient.past_history,
                'department': level.patient.department
            },
            'selected_drugs': level.selected_drugs
        }
        renderer.draw_diagnosis_context(level_data, y=3)

        # 标题栏
        title = f" 第 {level.level_number} 关：{level.title} "
        renderer.draw_header(title, 1)

        # 可选药品区域
        y += len(level.selected_drugs) + 2
        renderer.draw_text("【可选药品】请选择：", y, 2, highlight=True)

        # 药品列表
        for i, drug in enumerate(level.available_drugs):
            prefix = " ▶" if i == self.selected_index else "  "
            highlight = i == self.selected_index
            renderer.draw_text(f"{prefix} {i + 1}. {drug}", y + i + 1, 2, highlight=highlight)

        # 状态栏
        y = renderer.height - 5
        renderer.draw_text(f"得分: {score}", y, 2, highlight=True)
        renderer.draw_text(f"生命: {'❤' * health}{'♡' * (max_health - health)}", y, 15)
        if self.start_time > 0:
            elapsed = int(time.time() - self.start_time)
            remaining = max(0, self.time_limit - elapsed)
            time_color = None if remaining > 10 else 4  # 红色警告
            renderer.draw_text(f"剩余时间: {remaining}秒", y, 35, color=time_color)

        # 底部提示
        renderer.draw_text("↑↓ 选择药品 | Enter 确认 | Esc 返回菜单", renderer.height - 2, 2, dim=True)

        renderer.refresh()

    def run_level(self, level: Level, score: int, health: int, max_health: int) -> Optional[str]:
        """
        运行关卡界面

        Args:
            level: Level对象
            score: 当前得分
            health: 当前生命值
            max_health: 最大生命值

        Returns:
            选中的药品名称，或 None 表示返回
        """
        self.selected_index = 0
        self.start_time = time.time()
        self.time_limit = level.time_limit
        self.input_handler.set_items(len(level.available_drugs))

        self.display_level(level, score, health, max_health)

        while True:
            key = self.renderer.get_ch()
            action = self.input_handler.handle_navigation(key)

            if action == 'up':
                if self.selected_index > 0:
                    self.selected_index -= 1
                self.display_level(level, score, health, max_health)
            elif action == 'down':
                if self.selected_index < len(level.available_drugs) - 1:
                    self.selected_index += 1
                self.display_level(level, score, health, max_health)
            elif action == 'enter':
                return level.available_drugs[self.selected_index]
            elif action == 'escape':
                return None

            # 检查超时
            if self.start_time > 0:
                elapsed = int(time.time() - self.start_time)
                if elapsed >= self.time_limit:
                    return None  # 超时返回

            # 数字键选择
            if 49 <= key <= 57:  # 1-9
                idx = key - 49
                if idx < len(level.available_drugs):
                    return level.available_drugs[idx]


class CardBuildInterface:
    """集换式卡组构建界面"""

    def __init__(self, renderer: Optional[CLIRenderer] = None):
        """初始化卡组构建界面"""
        self.renderer = renderer or create_renderer()
        self.input_handler = InputHandler()
        self.selected_index = 0
        self.mode = 'add'  # 'add' or 'conflict'
        self.added_drugs = set()
        self.conflict_drugs = set()

    def display(self, level: Level, score: int, health: int, max_health: int):
        """显示卡组构建界面"""
        self._draw(level, score, health, max_health)

    def _draw(self, level: Level, score: int, health: int, max_health: int):
        """绘制卡组构建界面"""
        renderer = self.renderer
        renderer.clear_screen()

        # 使用诊断情境展示
        level_data = {
            'patient': {
                'age': level.patient.age,
                'gender': level.patient.gender,
                'diagnosis': level.patient.diagnosis,
                'chief_complaint': level.patient.chief_complaint,
                'past_history': level.patient.past_history,
                'department': level.patient.department
            },
            'selected_drugs': level.selected_drugs
        }
        start_y = renderer.draw_diagnosis_context(level_data, y=3)

        # 标题栏
        title = f" 第 {level.level_number} 关：{level.title} - 卡组构建模式 "
        renderer.draw_header(title, 1)

        # 模式选择
        mode_text = "当前模式：【添加到处方】" if self.mode == 'add' else "当前模式：【标记为互斥】"
        color = 5 if self.mode == 'add' else 4
        renderer.draw_text(mode_text, 2, 2, highlight=True, color=color)

        # 已选择的药品
        y = start_y + 1
        if self.added_drugs:
            renderer.draw_text(f"【添加到处方】: {' '.join(self.added_drugs)}", y, 2, color=5)
            y += 1
        if self.conflict_drugs:
            renderer.draw_text(f"【标记为互斥】: {' '.join(self.conflict_drugs)}", y, 2, color=4)
            y += 1

        # 可选药品列表
        y += 3
        renderer.draw_text("【可选药品】", y, 2, highlight=True)

        for i, drug in enumerate(level.available_drugs):
            prefix = " ▶" if i == self.selected_index else "  "
            highlight = i == self.selected_index

            # 检查是否已选择
            if drug in self.added_drugs:
                marker = " ✓添加"
                color = 5
            elif drug in self.conflict_drugs:
                marker = " ✗互斥"
                color = 4
            else:
                marker = ""
                color = None

            renderer.draw_text(f"{prefix} {i + 1}. {drug}{marker}", y + i + 1, 2, highlight=highlight, color=color)

        # 状态栏
        y = renderer.height - 5
        renderer.draw_text(f"得分: {score}", y, 2, highlight=True)
        renderer.draw_text(f"生命: {'❤' * health}{'♡' * (max_health - health)}", y, 15)

        # 底部提示
        renderer.draw_text("↑↓ 选择 | Space 切换添加/互斥 | Enter 提交 | Esc 取消", renderer.height - 2, 2, dim=True)
        renderer.draw_text("提示：将可添加药品归入上方【添加到处方】，其余归入【标记为互斥】", renderer.height - 1, 2, dim=True)

        renderer.refresh()

    def run(self, level: Level, score: int, health: int, max_health: int) -> tuple:
        """
        运行卡组构建界面

        Args:
            level: Level对象
            score: 当前得分
            health: 当前生命值
            max_health: 最大生命值

        Returns:
            (added_drugs, conflict_drugs) 元组，或 (None, None) 表示取消
        """
        self.selected_index = 0
        self.mode = 'add'
        self.added_drugs = set()
        self.conflict_drugs = set()
        self.input_handler.set_items(len(level.available_drugs))

        self.display(level, score, health, max_health)

        while True:
            key = self.renderer.get_ch()
            action = self.input_handler.handle_navigation(key)

            if action == 'up':
                if self.selected_index > 0:
                    self.selected_index -= 1
                self.display(level, score, health, max_health)
            elif action == 'down':
                if self.selected_index < len(level.available_drugs) - 1:
                    self.selected_index += 1
                self.display(level, score, health, max_health)
            elif key == 32:  # Space
                # 切换模式
                self.mode = 'conflict' if self.mode == 'add' else 'add'
                self.display(level, score, health, max_health)
            elif action == 'enter':
                # 确认选择
                drug = level.available_drugs[self.selected_index]
                if self.mode == 'add':
                    self.added_drugs.add(drug)
                    if drug in self.conflict_drugs:
                        self.conflict_drugs.remove(drug)
                else:
                    self.conflict_drugs.add(drug)
                    if drug in self.added_drugs:
                        self.added_drugs.remove(drug)
                self.display(level, score, health, max_health)
            elif action == 'escape':
                return None, None

        return self.added_drugs, self.conflict_drugs


def show_level(level: Level, score: int, health: int, max_health: int) -> Optional[str]:
    """
    显示关卡并获取用户选择

    Args:
        level: Level对象
        score: 当前得分
        health: 当前生命值
        max_health: 最大生命值

    Returns:
        选中的药品名称
    """
    interface = LevelInterface()
    return interface.run_level(level, score, health, max_health)


def show_card_build(level: Level, score: int, health: int, max_health: int) -> tuple:
    """
    显示卡组构建界面

    Args:
        level: Level对象
        score: 当前得分
        health: 当前生命值
        max_health: 最大生命值

    Returns:
        (added_drugs, conflict_drugs)
    """
    interface = CardBuildInterface()
    return interface.run(level, score, health, max_health)