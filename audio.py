"""
音效与反馈系统
正确音、错误音、通关音，使用终端响铃或文本符号模拟
"""
import sys
import os


class AudioFeedback:
    """音效反馈系统"""

    def __init__(self, enabled: bool = True, use_bell: bool = True):
        """
        初始化音效系统

        Args:
            enabled: 是否启用音效
            use_bell: 是否使用终端响铃（Windows 可能有兼容性问题）
        """
        self.enabled = enabled
        self.use_bell = use_bell

    def play_correct(self):
        """播放正确音"""
        if not self.enabled:
            return

        if self.use_bell:
            # 终端响铃 (ASCII 7)
            sys.stdout.write('\a')
            sys.stdout.flush()

        # 打印视觉反馈符号（跨平台）
        print(" ✓✓✓ ", end='', flush=True)

    def play_wrong(self):
        """播放错误音"""
        if not self.enabled:
            return

        if self.use_bell:
            # 错误音 - 两声铃
            sys.stdout.write('\a\a')
            sys.stdout.flush()

        print(" ✗✗✗ ", end='', flush=True)

    def play_victory(self):
        """播放通关音"""
        if not self.enabled:
            return

        if self.use_bell:
            # 通关音 - 三声铃
            sys.stdout.write('\a\a\a')
            sys.stdout.flush()

        print(" 🎉🎉🎉 ", end='', flush=True)

    def play_level_up(self):
        """播放升级音"""
        if not self.enabled:
            return

        if self.use_bell:
            sys.stdout.write('\a')
            sys.stdout.flush()

        print(" ★ ", end='', flush=True)

    def beep(self):
        """普通提示音"""
        if self.enabled and self.use_bell:
            sys.stdout.write('\a')
            sys.stdout.flush()


class TextFeedback:
    """纯文本反馈（无音效时的替代方案）"""

    CORRECT_SYMBOLS = ["✓", "✔", "V", "☆"]
    WRONG_SYMBOLS = ["✗", "✘", "X", "★"]
    VICTORY_SYMBOLS = ["🎉", "🏆", "★", "✨"]

    def __init__(self, style: str = "unicode"):
        """
        初始化文本反馈

        Args:
            style: 反馈风格 ("unicode", "simple", "fancy")
        """
        self.style = style
        self.counter = 0

    def show_correct(self, message: str = ""):
        """显示正确反馈"""
        self.counter += 1
        if self.style == "unicode":
            symbol = self.CORRECT_SYMBOLS[self.counter % len(self.CORRECT_SYMBOLS)]
            print(f"\n{symbol} 正确！{message}")
        elif self.style == "simple":
            print("\n[OK] 正确！" + (f" {message}" if message else ""))
        else:
            print(f"\n★ 正确！★ {message}")

    def show_wrong(self, message: str = ""):
        """显示错误反馈"""
        self.counter += 1
        if self.style == "unicode":
            symbol = self.WRONG_SYMBOLS[self.counter % len(self.WRONG_SYMBOLS)]
            print(f"\n{symbol} 错误！{message}")
        elif self.style == "simple":
            print("\n[ERROR] 错误！" + (f" {message}" if message else ""))
        else:
            print(f"\n✗ 错误！✗ {message}")

    def show_victory(self, final_score: int = 0):
        """显示通关反馈"""
        if self.style == "unicode":
            print(f"\n🎉🎉🎉 恭喜通关！最终得分：{final_score} 🎉🎉🎉")
        elif self.style == "simple":
            print(f"\n[COMPLETE] 游戏完成！得分：{final_score}")
        else:
            print(f"\n★通关★ 得分：{final_score}")

    def show_progress(self, current: int, total: int):
        """显示进度"""
        pct = int(current / total * 100) if total > 0 else 0
        bar_len = 20
        filled = int(bar_len * current / total) if total > 0 else 0
        bar = "█" * filled + "░" * (bar_len - filled)
        print(f"\n进度：[{bar}] {current}/{total} ({pct}%)")


def create_audio_feedback() -> AudioFeedback:
    """创建音效反馈实例（自动检测环境）"""
    # 检测是否为 Windows 或不支持响铃的环境
    is_windows = sys.platform == 'win32' or os.name == 'nt'

    # Windows 环境下可能不支持 \a，使用文本反馈作为替代
    use_bell = not is_windows

    return AudioFeedback(enabled=True, use_bell=use_bell)


def create_text_feedback(style: str = "unicode") -> TextFeedback:
    """创建文本反馈实例"""
    return TextFeedback(style=style)


# 全局实例
_audio: AudioFeedback = None
_text: TextFeedback = None


def get_audio() -> AudioFeedback:
    """获取全局音效实例"""
    global _audio
    if _audio is None:
        _audio = create_audio_feedback()
    return _audio


def get_text() -> TextFeedback:
    """获取全局文本反馈实例"""
    global _text
    if _text is None:
        _text = create_text_feedback()
    return _text


def play_correct():
    """播放正确音效"""
    get_audio().play_correct()


def play_wrong():
    """播放错误音效"""
    get_audio().play_wrong()


def play_victory():
    """播放通关音效"""
    get_audio().play_victory()


def feedback_correct(message: str = ""):
    """正确反馈（音效+文本）"""
    audio = get_audio()
    text = get_text()
    audio.play_correct()
    text.show_correct(message)


def feedback_wrong(message: str = ""):
    """错误反馈（音效+文本）"""
    audio = get_audio()
    text = get_text()
    audio.play_wrong()
    text.show_wrong(message)


def feedback_victory(final_score: int = 0):
    """通关反馈（音效+文本）"""
    audio = get_audio()
    text = get_text()
    audio.play_victory()
    text.show_victory(final_score)


if __name__ == "__main__":
    # 测试音效系统
    print("测试音效系统：")
    print("\n正确反馈：")
    feedback_correct("药品可以添加到处方")

    print("\n错误反馈：")
    feedback_wrong("药品存在互斥禁忌")

    print("\n通关反馈：")
    feedback_victory(1000)

    print("\n文本反馈测试：")
    text = create_text_feedback()
    text.show_progress(7, 28)