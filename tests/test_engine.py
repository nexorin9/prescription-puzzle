"""
单元测试 - 游戏引擎
测试关卡加载、得分计算、游戏流程
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import unittest
from game.engine import GameEngine
from game.state import GameStateManager


class TestGameEngine(unittest.TestCase):
    """测试游戏引擎"""

    def setUp(self):
        """设置测试环境"""
        self.engine = GameEngine()

    def test_engine_initialization(self):
        """测试引擎初始化"""
        self.assertIsNotNone(self.engine)
        self.assertGreater(len(self.engine.levels), 0)

    def test_load_level(self):
        """测试关卡加载"""
        result = self.engine.load_level(1)
        self.assertTrue(result)
        self.assertIsNotNone(self.engine.get_current_level())

    def test_get_level(self):
        """测试获取指定关卡"""
        level = self.engine.get_level(1)
        self.assertIsNotNone(level)
        self.assertEqual(level.level_number, 1)

    def test_get_total_levels(self):
        """测试获取总关卡数"""
        total = self.engine.get_total_levels()
        self.assertGreater(total, 0)

    def test_check_answer_correct(self):
        """测试正确答案"""
        self.engine.load_level(1)
        level = self.engine.get_current_level()
        if level and level.correct_add:
            drug = level.correct_add[0]
            is_correct, message = self.engine.check_answer(drug)
            self.assertTrue(is_correct)

    def test_check_answer_conflict(self):
        """测试互斥答案"""
        self.engine.load_level(1)
        level = self.engine.get_current_level()
        if level and level.correct_conflict:
            drug = level.correct_conflict[0]
            is_correct, message = self.engine.check_answer(drug)
            self.assertTrue(is_correct)  # 选择了互斥药也是正确的


class TestGameState(unittest.TestCase):
    """测试游戏状态"""

    def setUp(self):
        """设置测试环境"""
        self.state_manager = GameStateManager()

    def test_initial_state(self):
        """测试初始状态"""
        state = self.state_manager.get_state()
        self.assertEqual(state.current_level, 1)
        self.assertEqual(state.score, 0)
        self.assertEqual(state.health, 3)

    def test_add_score(self):
        """测试添加分数"""
        self.state_manager.add_score(10)
        self.assertEqual(self.state_manager.get_score(), 10)

    def test_lose_health(self):
        """测试扣除生命值"""
        self.state_manager.lose_health()
        self.assertEqual(self.state_manager.get_health(), 2)

    def test_game_over(self):
        """测试游戏结束判定"""
        self.state_manager.lose_health()
        self.state_manager.lose_health()
        self.state_manager.lose_health()
        self.assertTrue(self.state_manager.is_game_over())

    def test_complete_level(self):
        """测试关卡完成"""
        self.state_manager.complete_level(1)
        self.assertTrue(self.state_manager.is_level_completed(1))
        self.assertEqual(self.state_manager.get_completed_count(), 1)

    def test_record_answer(self):
        """测试记录答题"""
        self.state_manager.record_answer(True)
        self.state_manager.record_answer(False)
        state = self.state_manager.get_state()
        self.assertEqual(state.total_played, 2)
        self.assertEqual(state.correct_answers, 1)
        self.assertEqual(state.wrong_answers, 1)


class TestGameIntegration(unittest.TestCase):
    """测试游戏集成"""

    def setUp(self):
        """设置测试环境"""
        self.engine = GameEngine()
        self.state_manager = GameStateManager()
        self.state_manager.reset()

    def test_game_loop(self):
        """测试游戏主循环"""
        # 加载第一关
        self.engine.load_level(1)
        level = self.engine.get_current_level()
        self.assertIsNotNone(level)

        # 提交正确答案
        if level.correct_add:
            drug = level.correct_add[0]
            is_correct, message = self.engine.submit_answer(drug)
            self.assertTrue(is_correct)
            self.assertEqual(self.engine.get_score(), level.score)

    def test_game_over_flow(self):
        """测试游戏结束流程"""
        self.state_manager.reset()
        # 连续答错3次
        for _ in range(3):
            self.state_manager.lose_health()
        self.assertTrue(self.state_manager.is_game_over())


if __name__ == '__main__':
    unittest.main()