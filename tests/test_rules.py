"""
单元测试 - 规则引擎
测试互斥判定、规则加载、冲突检测
"""
import sys
from pathlib import Path
import json

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import unittest
from game.level import Level


class TestLevelModel(unittest.TestCase):
    """测试关卡数据模型"""

    def setUp(self):
        """设置测试数据"""
        self.level_data = {
            "level_id": "test_001",
            "level_number": 1,
            "title": "测试关卡",
            "description": "测试关卡描述",
            "difficulty": "easy",
            "patient": {
                "age": 68,
                "gender": "男",
                "diagnosis": "原发性高血压",
                "chief_complaint": "头晕、头痛1周",
                "past_history": ["高血压病史5年"],
                "department": "心内科"
            },
            "selected_drugs": ["卡托普利"],
            "available_drugs": ["厄贝沙坦", "螺内酯", "氢氯噻嗪", "硝苯地平"],
            "correct_add": ["氢氯噻嗪", "硝苯地平"],
            "correct_conflict": ["厄贝沙坦", "螺内酯"],
            "explanation": "卡托普利与厄贝沙坦联用可能增加风险",
            "hint": "注意同类药物叠加",
            "time_limit": 60,
            "score": 10
        }

    def test_level_creation(self):
        """测试关卡创建"""
        level = Level.model_validate(self.level_data)
        self.assertEqual(level.level_number, 1)
        self.assertEqual(level.title, "测试关卡")
        self.assertEqual(len(level.selected_drugs), 1)

    def test_correct_add_detection(self):
        """测试可添加药品判定"""
        level = Level.model_validate(self.level_data)
        self.assertTrue("氢氯噻嗪" in level.correct_add)
        self.assertTrue("厄贝沙坦" in level.correct_conflict)

    def test_check_answer_correct(self):
        """测试正确答案判定"""
        level = Level.model_validate(self.level_data)
        is_add, is_conflict = level.check_answer("氢氯噻嗪")
        self.assertTrue(is_add)

    def test_check_answer_conflict(self):
        """测试互斥答案判定"""
        level = Level.model_validate(self.level_data)
        is_add, is_conflict = level.check_answer("厄贝沙坦")
        self.assertTrue(is_conflict)


class TestDrugRules(unittest.TestCase):
    """测试药品互斥规则"""

    def test_rules_file_exists(self):
        """测试规则文件是否存在"""
        rules_path = project_root / "data" / "drug_rules.json"
        self.assertTrue(rules_path.exists())

    def test_rules_file_valid_json(self):
        """测试规则文件是否为有效JSON"""
        rules_path = project_root / "data" / "drug_rules.json"
        with open(rules_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertIn('interactions', data)

    def test_rules_structure(self):
        """测试规则数据结构"""
        rules_path = project_root / "data" / "drug_rules.json"
        with open(rules_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 数据结构是 interactions 列表
        interactions = data['interactions']
        self.assertTrue(len(interactions) > 0)
        first = interactions[0]
        self.assertIn('drug_name', first)
        self.assertIn('interactions', first)
        if first['interactions']:
            rule = first['interactions'][0]
            self.assertIn('drug_a', rule)
            self.assertIn('drug_b', rule)
            self.assertIn('reason', rule)
            self.assertIn('risk_level', rule)


class TestLevelsFile(unittest.TestCase):
    """测试关卡文件"""

    def test_levels_file_exists(self):
        """测试关卡文件是否存在"""
        levels_path = project_root / "data" / "levels.json"
        self.assertTrue(levels_path.exists())

    def test_levels_file_valid_json(self):
        """测试关卡文件是否为有效JSON"""
        levels_path = project_root / "data" / "levels.json"
        with open(levels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertIn('levels', data)

    def test_level_count(self):
        """测试关卡数量"""
        levels_path = project_root / "data" / "levels.json"
        with open(levels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertGreaterEqual(len(data['levels']), 28)

    def test_each_level_has_required_fields(self):
        """测试每个关卡都有必需字段"""
        levels_path = project_root / "data" / "levels.json"
        with open(levels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        required_fields = [
            'level_id', 'level_number', 'title', 'description',
            'difficulty', 'patient', 'selected_drugs', 'available_drugs',
            'correct_add', 'correct_conflict', 'explanation'
        ]

        for level in data['levels']:
            for field in required_fields:
                self.assertIn(field, level, f"关卡 {level.get('level_id')} 缺少字段 {field}")


if __name__ == '__main__':
    unittest.main()