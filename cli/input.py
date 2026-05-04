"""
CLI输入处理器
处理键盘输入（方向键选择、数字键确认）、鼠标点击支持
"""
import sys
from typing import Optional, Callable, Tuple


class InputHandler:
    """CLI输入处理器"""

    # 方向键定义
    KEY_UP = 259
    KEY_DOWN = 258
    KEY_LEFT = 260
    KEY_RIGHT = 261
    KEY_ENTER = 10
    KEY_ESCAPE = 27
    KEY_BACKSPACE = 127

    # 数字键范围
    KEY_1 = 49
    KEY_9 = 57

    def __init__(self):
        """初始化输入处理器"""
        self.current_index = 0
        self.item_count = 0

    def set_items(self, count: int):
        """
        设置选项数量

        Args:
            count: 选项总数
        """
        self.item_count = count
        if self.current_index >= count:
            self.current_index = max(0, count - 1)

    def get_input(self) -> int:
        """
        获取用户输入

        Returns:
            按键代码
        """
        return self._get_ch()

    def _get_ch(self) -> int:
        """
        获取单个字符（跨平台兼容）

        Returns:
            字符的 ASCII/Unicode 值
        """
        try:
            # Unix/Linux/macOS
            import tty
            import termios
            import os

            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
                if ch == '\x1b':  # ESC序列的开始
                    # 可能是方向键
                    next1 = sys.stdin.read(1)
                    if next1 == '[':
                        next2 = sys.stdin.read(1)
                        if next2 == 'A':
                            return self.KEY_UP
                        elif next2 == 'B':
                            return self.KEY_DOWN
                        elif next2 == 'C':
                            return self.KEY_RIGHT
                        elif next2 == 'D':
                            return self.KEY_LEFT
                    return self.KEY_ESCAPE
                return ord(ch)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        except (ImportError, AttributeError):
            # Windows 或其他
            import msvcrt
            if msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch == b'\xe0':  # 方向键前缀
                    ch = msvcrt.getch()
                    if ch == b'H':
                        return self.KEY_UP
                    elif ch == b'P':
                        return self.KEY_DOWN
                    return 0
                return ord(ch)
            return 0

    def handle_navigation(self, key: int) -> Optional[str]:
        """
        处理导航输入

        Args:
            key: 按键代码

        Returns:
            动作描述：'up', 'down', 'enter', 'escape', 'number', 或 None
        """
        if key == self.KEY_UP:
            if self.current_index > 0:
                self.current_index -= 1
            return 'up'
        elif key == self.KEY_DOWN:
            if self.current_index < self.item_count - 1:
                self.current_index += 1
            return 'down'
        elif key == self.KEY_ENTER:
            return 'enter'
        elif key == self.KEY_ESCAPE:
            return 'escape'
        elif self.KEY_1 <= key <= min(self.KEY_9, self.KEY_1 + self.item_count - 1):
            # 数字键选择
            self.current_index = key - self.KEY_1
            return 'enter'
        return None

    def get_current_index(self) -> int:
        """获取当前选中索引"""
        return self.current_index

    def set_current_index(self, index: int):
        """设置当前选中索引"""
        if 0 <= index < self.item_count:
            self.current_index = index

    def reset(self):
        """重置输入状态"""
        self.current_index = 0


class MenuNavigator:
    """菜单导航器"""

    def __init__(self, items: list):
        """
        初始化菜单导航器

        Args:
            items: 菜单项列表
        """
        self.items = items
        self.input_handler = InputHandler()
        self.input_handler.set_items(len(items))

    def run(self, on_select: Optional[Callable[[int], None]] = None) -> int:
        """
        运行菜单导航

        Args:
            on_select: 选择时的回调函数，参数为选中索引

        Returns:
            选中的索引，或 -1 表示退出
        """
        while True:
            key = self.input_handler.get_input()
            action = self.input_handler.handle_navigation(key)

            if action == 'enter':
                index = self.input_handler.get_current_index()
                if on_select:
                    on_select(index)
                return index
            elif action == 'escape':
                return -1
            elif action == 'up':
                index = self.input_handler.get_current_index()
                self._refresh_display(index)
            elif action == 'down':
                index = self.input_handler.get_current_index()
                self._refresh_display(index)

    def _refresh_display(self, selected: int):
        """刷新显示（由子类重写）"""
        pass


class DrugSelector:
    """药品选择器"""

    def __init__(self, drugs: list):
        """
        初始化药品选择器

        Args:
            drugs: 药品列表
        """
        self.drugs = drugs
        self.selected = set()
        self.input_handler = InputHandler()
        self.input_handler.set_items(len(drugs))

    def toggle_select(self, index: int):
        """
        切换选择状态

        Args:
            index: 药品索引
        """
        drug = self.drugs[index]
        if drug in self.selected:
            self.selected.remove(drug)
        else:
            self.selected.add(drug)

    def is_selected(self, drug: str) -> bool:
        """检查药品是否已选中"""
        return drug in self.selected

    def get_selected(self) -> set:
        """获取已选中的药品集合"""
        return self.selected.copy()

    def clear(self):
        """清除所有选择"""
        self.selected.clear()

    def run(self) -> Tuple[set, set]:
        """
        运行选择器

        Returns:
            (添加到处方列表, 标记为互斥列表)
        """
        mode = 'add'  # 'add' 或 'conflict'
        while True:
            key = self.input_handler.get_input()
            action = self.input_handler.handle_navigation(key)

            if action == 'enter':
                index = self.input_handler.get_current_index()
                drug = self.drugs[index]
                self.toggle_select(index)
                self._refresh_display(index, mode, self.selected)
            elif action == 'escape':
                # 完成选择
                break
            elif action == 'up':
                index = self.input_handler.get_current_index()
                self._refresh_display(index, mode, self.selected)
            elif action == 'down':
                index = self.input_handler.get_current_index()
                self._refresh_display(index, mode, self.selected)

            # Tab 切换模式（可选）
            if key == 9:  # Tab
                mode = 'conflict' if mode == 'add' else 'add'
                self._refresh_display(self.input_handler.get_current_index(), mode, self.selected)

        # 分离添加到处方和标记为互斥
        add_list = self.selected.copy()
        conflict_list = set(self.drugs) - self.selected
        return add_list, conflict_list

    def _refresh_display(self, selected: int, mode: str, selected_set: set):
        """刷新显示（由子类重写）"""
        pass


class TimeoutInput:
    """超时输入处理"""

    def __init__(self, timeout_seconds: int = 60):
        """
        初始化超时输入

        Args:
            timeout_seconds: 超时秒数
        """
        self.timeout = timeout_seconds

    def get_input_with_timeout(self) -> Optional[int]:
        """
        获取输入（带超时）

        Returns:
            按键代码，或 None 表示超时
        """
        import select
        import sys

        if sys.stdin in select.select([sys.stdin], [], [], self.timeout)[0]:
            return sys.stdin.read(1)
        return None


from typing import Tuple