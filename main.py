"""
处方合规套装谜题器 - 主入口
命令行参数解析、启动游戏、异常处理
"""
import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from game.engine import get_engine
from game.state import get_state_manager
from cli.main_menu import show_main_menu, show_rules, show_leaderboard
from cli.renderer import create_renderer
from reports.generator import generate_learning_report


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="处方合规套装谜题器 - 在游戏中学习药品互斥规则"
    )
    parser.add_argument(
        '--level', '-l',
        type=int,
        default=None,
        help='从指定关卡开始'
    )
    parser.add_argument(
        '--continue', '-c',
        action='store_true',
        dest='use_continue',
        help='继续上次游戏'
    )
    parser.add_argument(
        '--difficulty', '-d',
        choices=['easy', 'normal', 'hard'],
        default='normal',
        help='设置游戏难度'
    )
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='禁用彩色输出'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='生成学习报告后退出'
    )
    return parser.parse_args()


def show_banner():
    """显示横幅"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║     处方合规套装谜题器 (Prescription Puzzle)              ║
║     药品互斥规则学习与训练系统                              ║
╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def handle_main_menu():
    """处理主菜单"""
    engine = get_engine()
    state_manager = get_state_manager()

    while True:
        choice = show_main_menu()

        if choice == -1:
            # 退出
            print("感谢使用！再见。")
            break

        elif choice == 0:
            # 开始新游戏
            engine.reset_game()
            run_game_loop(engine)

        elif choice == 1:
            # 继续游戏
            if state_manager.has_save_data():
                state_manager.load()
                current = state_manager.get_state().current_level
                engine.load_level(current)
                run_game_loop(engine)
            else:
                print("没有找到存档，将开始新游戏。")
                engine.reset_game()
                run_game_loop(engine)

        elif choice == 2:
            # 规则说明
            show_rules()

        elif choice == 3:
            # 排行榜
            show_leaderboard([])

        elif choice == 4:
            # 退出
            print("感谢使用！再见。")
            break


def run_game_loop(engine):
    """运行游戏主循环"""
    state_manager = get_state_manager()
    renderer = create_renderer()

    while True:
        # 检查游戏是否结束
        if state_manager.is_game_over():
            stats = engine.get_statistics()
            from cli.result_view import show_feedback
            from game.state import get_state_manager
            completed, total = engine.get_progress()
            accuracy = state_manager.get_accuracy()
            show_feedback(False, "游戏结束", "", 0, 0, True,
                         stats['score'], completed, total, accuracy)
            print(f"\n游戏结束！最终得分：{stats['score']}")
            generate_learning_report(stats)
            break

        # 获取当前关卡
        level = engine.get_current_level()
        if not level:
            # 没有更多关卡，通关
            stats = engine.get_statistics()
            print(f"\n恭喜通关！最终得分：{stats['score']}")
            generate_learning_report(stats)
            break

        # 显示关卡信息（简化版本，无 curses 终端）
        print(f"\n{'='*60}")
        print(f"第 {level.level_number} 关：{level.title}")
        print(f"患者：{level.patient.get('age', '?')}岁 {level.patient.get('gender', '?')} | 诊断：{level.patient.get('diagnosis', '?')}")
        print(f"已在处方：{' | '.join(level.selected_drugs)}")
        print(f"{'='*60}")
        print(f"\n可选药品：")
        for i, drug in enumerate(level.available_drugs, 1):
            print(f"  {i}. {drug}")

        stats = engine.get_statistics()
        print(f"\n当前得分: {stats['score']} | 生命: {'❤'*state_manager.get_health()}{'♡'*(3-state_manager.get_health())}")

        # 获取用户输入
        try:
            choice = input("\n请选择药品编号（输入q返回菜单）：").strip()
        except EOFError:
            break

        if choice.lower() == 'q':
            # 保存并返回菜单
            state_manager.save()
            break

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(level.available_drugs):
                drug = level.available_drugs[idx]
                is_correct, message = engine.submit_answer(drug)

                print(f"\n{'✓ 正确！' if is_correct else '✗ 错误！'} {message}")

                if is_correct:
                    print(f"说明：{level.explanation}")
                else:
                    if not state_manager.lose_health():
                        # 生命值耗尽，让循环自然到达游戏结束检查
                        pass

                # 自动进入下一关或结束
                input("\n按 Enter 继续...")
            else:
                print("无效选择，请重新输入。")
        except ValueError:
            print("无效输入，请输入数字编号。")


def main():
    """主函数"""
    args = parse_args()

    # 显示横幅
    if not args.no_color:
        show_banner()

    # 生成报告模式
    if args.report:
        stats = get_engine().get_statistics()
        report_path = generate_learning_report(stats)
        print(f"学习报告已生成：{report_path}")
        return

    # 初始化
    engine = get_engine()
    state_manager = get_state_manager()

    # 设置难度
    if args.difficulty:
        engine.set_difficulty(args.difficulty)

    # 从指定关卡开始
    if args.level:
        engine.load_level(args.level)
    elif args.use_continue or state_manager.has_save_data():
        # 继续游戏
        state_manager.load()
        current = state_manager.get_state().current_level
        engine.load_level(current)

    # 运行主菜单
    handle_main_menu()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n游戏已退出。")
        sys.exit(0)
    except Exception as e:
        print(f"\n发生错误：{e}")
        sys.exit(1)