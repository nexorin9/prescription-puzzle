"""
CLI界面渲染器
绘制游戏主界面（关卡信息、选项列表、得分、血量），使用curses库实现跨平台终端渲染
"""
try:
    import curses
except ImportError:
    curses = None
import sys
from typing import Optional, List, Tuple


class ColorPair:
    """颜色定义"""
    HEADER = 1
    BODY = 2
    HIGHLIGHT = 3
    ERROR = 4
    SUCCESS = 5
    BORDER = 6
    DIM = 7
    HEALTH = 8
    SCORE = 9


class CLIRenderer:
    """CLI渲染器"""

    def __init__(self, stdscr=None):
        """初始化渲染器"""
        if curses is None:
            raise ModuleNotFoundError("curses module not available")
        self.stdscr = stdscr or curses.initscr()
        self.height, self.width = self.stdscr.getmaxyx()
        self.colors_initialized = False

        # 初始化颜色
        self._init_colors()

        # 清除屏幕
        self.stdscr.clear()
        self.stdscr.refresh()

    def _init_colors(self):
        """初始化颜色对"""
        if curses and curses.has_colors():
            curses.start_color()
            curses.use_default_colors()

            # 颜色对定义
            curses.init_pair(ColorPair.HEADER, curses.COLOR_YELLOW, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.BODY, curses.COLOR_WHITE, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.HIGHLIGHT, curses.COLOR_CYAN, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.ERROR, curses.COLOR_RED, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.SUCCESS, curses.COLOR_GREEN, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.BORDER, curses.COLOR_BLUE, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.DIM, curses.COLOR_WHITE, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.HEALTH, curses.COLOR_RED, curses.COLOR_BLACK)
            curses.init_pair(ColorPair.SCORE, curses.COLOR_YELLOW, curses.COLOR_BLACK)

            self.colors_initialized = True

    def clear_screen(self):
        """清除屏幕"""
        self.stdscr.clear()

    def refresh(self):
        """刷新屏幕"""
        self.stdscr.refresh()

    def get_ch(self) -> int:
        """获取按键"""
        return self.stdscr.getch()

    def draw_border(self):
        """绘制边框"""
        self.stdscr.border()

    def draw_header(self, text: str, y: Optional[int] = None):
        """
        绘制标题栏

        Args:
            text: 标题文本
            y: 行号，None则居中
        """
        if y is None:
            y = 1

        # 计算居中位置
        x = (self.width - len(text)) // 2

        # 设置颜色并绘制
        if self.colors_initialized:
            self.stdscr.attron(curses.color_pair(ColorPair.HEADER))
        self.stdscr.addstr(y, x, text)
        if self.colors_initialized:
            self.stdscr.attroff(curses.color_pair(ColorPair.HEADER))

    def draw_text(self, text: str, y: int, x: int, highlight: bool = False, color: Optional[int] = None):
        """
        绘制文本

        Args:
            text: 文本内容
            y: 行号
            x: 列号
            highlight: 是否高亮
            color: 颜色对编号
        """
        if color and self.colors_initialized:
            self.stdscr.attron(curses.color_pair(color))
        elif highlight and self.colors_initialized:
            self.stdscr.attron(curses.color_pair(ColorPair.HIGHLIGHT))

        self.stdscr.addstr(y, x, text)

        if (color and self.colors_initialized) or (highlight and self.colors_initialized):
            if self.colors_initialized:
                if color:
                    self.stdscr.attroff(curses.color_pair(color))
                else:
                    self.stdscr.attroff(curses.color_pair(ColorPair.HIGHLIGHT))

    def draw_level_info(self, level_data: dict):
        """
        绘制关卡信息

        Args:
            level_data: 关卡数据字典，包含 title, description, difficulty, patient 等
        """
        y = 3

        # 关卡标题
        title = level_data.get('title', '未知关卡')
        self.draw_header(f" 第 {level_data.get('level_number', '?')} 关：{title} ", y)

        # 患者信息
        y += 2
        patient = level_data.get('patient', {})
        info = f"患者：{patient.get('age', '?')}岁 {patient.get('gender', '?')} | 诊断：{patient.get('diagnosis', '?')}"
        self.draw_text(info, y, 2)

        # 主诉
        y += 1
        chief = f"主诉：{patient.get('chief_complaint', '?')}"
        self.draw_text(chief, y, 2)

        # 既往史
        y += 1
        past = patient.get('past_history', [])
        if past:
            history = "既往史：" + "，".join(past[:3])  # 最多显示3条
            self.draw_text(history, y, 2, dim=True)

        # 已选药品
        y += 2
        selected = level_data.get('selected_drugs', [])
        if selected:
            self.draw_text(f"【已在处方中】{' | '.join(selected)}", y, 2, highlight=True)

        # 可选药品
        y += 2
        self.draw_text("可选药品：", y, 2)

    def draw_drug_list(self, drugs: List[str], y: int, start_x: int, selected_idx: int = -1, highlight_color: Optional[int] = None):
        """
        绘制药品列表

        Args:
            drugs: 药品列表
            y: 起始行号
            start_x: 起始列号
            selected_idx: 选中的索引，-1表示无选中
            highlight_color: 高亮颜色
        """
        for i, drug in enumerate(drugs):
            prefix = " > " if i == selected_idx else "   "
            color = highlight_color if i == selected_idx else None
            self.draw_text(f"{prefix}{drug}", y + i, start_x, color=color)

    def draw_status_bar(self, score: int, health: int, max_health: int, level: int, total: int):
        """
        绘制状态栏

        Args:
            score: 当前得分
            health: 当前生命值
            max_health: 最大生命值
            level: 当前关卡
            total: 总关卡数
        """
        y = self.height - 3

        # 得分
        score_text = f"得分: {score}"
        self.draw_text(score_text, y, 2, highlight=True, color=ColorPair.SCORE)

        # 生命值
        health_text = f"生命: {'❤' * health}{'♡' * (max_health - health)}"
        self.draw_text(health_text, y, 20, color=ColorPair.HEALTH)

        # 进度
        progress_text = f"进度: {level}/{total}"
        self.draw_text(progress_text, y, 45, dim=True)

    def draw_menu(self, items: List[str], selected: int, start_y: int):
        """
        绘制菜单

        Args:
            items: 菜单项列表
            selected: 选中的索引
            start_y: 起始行号
        """
        for i, item in enumerate(items):
            prefix = "▶ " if i == selected else "  "
            highlight = i == selected
            self.draw_text(f"{prefix}{item}", start_y + i, 5, highlight=highlight)

    def draw_result(self, is_correct: bool, message: str, explanation: str = ""):
        """
        绘制结果反馈

        Args:
            is_correct: 是否正确
            message: 结果消息
            explanation: 解析说明
        """
        y = self.height - 10

        # 结果颜色
        color = ColorPair.SUCCESS if is_correct else ColorPair.ERROR
        prefix = "✓" if is_correct else "✗"

        self.draw_text(f"{prefix} {message}", y, 2, highlight=True, color=color)

        # 解析
        if explanation:
            y += 1
            self.draw_text(f"说明：{explanation}", y, 2, dim=True)

    def draw_prompt(self, text: str, y: Optional[int] = None):
        """
        绘制提示信息

        Args:
            text: 提示文本
            y: 行号，None则在底部
        """
        if y is None:
            y = self.height - 2

        self.draw_text(text, y, 2, highlight=True)

    def draw_game_over(self, final_score: int, completed: int, total: int):
        """
        绘制游戏结束界面

        Args:
            final_score: 最终得分
            completed: 已完成关卡数
            total: 总关卡数
        """
        self.clear_screen()

        # 游戏结束标题
        self.draw_header(" ╔══════════════════════════════════╗ ", 5)
        self.draw_header(" ║          游 戏 结 束             ║ ", 6)
        self.draw_header(" ╚══════════════════════════════════╝ ", 7)

        # 统计信息
        y = 10
        self.draw_text(f"最终得分：{final_score}", y, 5)
        y += 1
        self.draw_text(f"通关进度：{completed}/{total}", y, 5)

        # 提示
        y += 3
        self.draw_prompt("按任意键返回主菜单...", y)

    def draw_victory(self, final_score: int, total: int):
        """
        绘制通关界面

        Args:
            final_score: 最终得分
            total: 总关卡数
        """
        self.clear_screen()

        # 胜利标题
        self.draw_header(" ╔══════════════════════════════════╗ ", 5)
        self.draw_header(" ║        🎉 恭喜通关！🎉          ║ ", 6)
        self.draw_header(" ╚══════════════════════════════════╝ ", 7)

        # 统计信息
        y = 10
        self.draw_text(f"最终得分：{final_score}", y, 5)
        y += 1
        self.draw_text(f"全部 {total} 关已通关！", y, 5)

        # 提示
        y += 3
        self.draw_prompt("按任意键返回主菜单...", y)

    def draw_help_text(self, texts: List[str], start_y: int):
        """
        绘制帮助文本

        Args:
            texts: 文本列表
            start_y: 起始行号
        """
        for i, text in enumerate(texts):
            self.draw_text(text, start_y + i, 2, dim=True)

    def draw_diagnosis_context(self, level_data: dict, y: int = 3):
        """
        绘制诊断情境展示

        Args:
            level_data: 关卡数据字典，包含 patient、selected_drugs 等
            y: 起始行号

        Returns:
            结束行号
        """
        patient = level_data.get('patient', {})

        # 患者基本信息卡片
        self.draw_text("┌─────────────────────────────────────────────────┐", y, 2)
        y += 1

        age = patient.get('age', '?')
        gender = patient.get('gender', '?')
        diagnosis = patient.get('diagnosis', '?')
        dept = patient.get('department', '')

        self.draw_text(f"│ 患者：{age}岁 {gender}                           │", y, 2)
        y += 1

        self.draw_text(f"│ 诊断：{diagnosis:<40} │", y, 2)
        y += 1

        if dept:
            self.draw_text(f"│ 科室：{dept:<42} │", y, 2)
            y += 1

        self.draw_text("├─────────────────────────────────────────────────┤", y, 2)
        y += 1

        # 主诉
        chief_complaint = patient.get('chief_complaint', '无')
        self.draw_text(f"│ 主诉：{chief_complaint:<42} │", y, 2)
        y += 1

        # 既往史
        past_history = patient.get('past_history', [])
        if past_history:
            self.draw_text("├─────────────────────────────────────────────────┤", y, 2)
            y += 1
            self.draw_text("│ 既往史：                                           │", y, 2)
            y += 1
            for hist in past_history[:3]:  # 最多显示3条
                self.draw_text(f"│   • {hist:<44} │", y, 2)
                y += 1

        # 已在处方中的药品
        selected_drugs = level_data.get('selected_drugs', [])
        if selected_drugs:
            self.draw_text("├─────────────────────────────────────────────────┤", y, 2)
            y += 1
            self.draw_text("│ 【已在处方中】                                      │", y, 2)
            y += 1
            for drug in selected_drugs:
                self.draw_text(f"│   + {drug:<44} │", y, 2)
                y += 1

        self.draw_text("└─────────────────────────────────────────────────┘", y, 2)
        y += 1

        return y

    def draw_card(self, drug_name: str, risk_level: str, is_selected: bool, y: int, x: int, width: int = 30):
        """
        绘制药品卡牌（ASCII艺术风格）

        Args:
            drug_name: 药品名称
            risk_level: 风险等级（high, medium, low）
            is_selected: 是否选中
            y: 起始行号
            x: 起始列号
            width: 卡牌宽度
        """
        # 边框字符
        top = "┌" + "─" * (width - 2) + "┐"
        bottom = "└" + "─" * (width - 2) + "┘"

        # 选择标记
        select_mark = "◉" if is_selected else "○"

        # 风险等级颜色
        if risk_level == "high":
            risk_icon = "⚠ 高风险"
        elif risk_level == "medium":
            risk_icon = "⚡ 中风险"
        else:
            risk_icon = "○ 低风险"

        # 绘制卡牌
        self.draw_text(top, y, x)
        self.draw_text(f"│ {select_mark} {drug_name:<{width-6}} │", y + 1, x)
        self.draw_text(f"│ {risk_icon:<{width-4}} │", y + 2, x)
        self.draw_text(bottom, y + 3, x)

    def clear_line(self, y: int):
        """清除指定行"""
        self.stdscr.move(y, 0)
        self.stdscr.clrtoeol()

    def clear_lines(self, start_y: int, end_y: int):
        """清除指定范围的行"""
        for y in range(start_y, end_y + 1):
            self.clear_line(y)

    def __del__(self):
        """析构函数，确保终端状态正确"""
        try:
            if curses:
                curses.endwin()
        except Exception:
            pass


def create_renderer() -> CLIRenderer:
    """创建渲染器（兼容Windows无curses情况）"""
    try:
        return CLIRenderer()
    except Exception:
        # Windows环境可能没有curses，使用简化版本
        return SimpleRenderer()


class SimpleRenderer:
    """简化渲染器（用于Windows或无curses环境）"""

    def __init__(self):
        self.height = 30
        self.width = 80

    def clear_screen(self):
        print("\n" * 30)

    def draw_header(self, text: str, y: Optional[int] = None):
        print(text)

    def draw_text(self, text: str, y: int, x: int, highlight: bool = False, color: Optional[int] = None):
        print(text)

    def draw_prompt(self, text: str, y: Optional[int] = None):
        print(text)

    def refresh(self):
        pass

    def get_ch(self) -> int:
        return 0

    def draw_diagnosis_context(self, level_data: dict, y: int = 3):
        """绘制诊断情境展示（SimpleRenderer版本）"""
        patient = level_data.get('patient', {})
        selected_drugs = level_data.get('selected_drugs', [])

        print(f"患者：{patient.get('age', '?')}岁 {patient.get('gender', '?')} | 诊断：{patient.get('diagnosis', '?')}")
        print(f"主诉：{patient.get('chief_complaint', '?')}")
        history = patient.get('past_history', [])
        if history:
            print(f"既往史：{'，'.join(history[:3])}")
        if selected_drugs:
            print(f"已在处方：{' | '.join(selected_drugs)}")
        return y