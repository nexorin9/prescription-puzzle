"""
游戏引擎核心
关卡加载、答案判定、得分计算、游戏流程控制
"""
import json
from pathlib import Path
from typing import List, Optional, Dict, Tuple
from pydantic import ValidationError
from .level import Level
from .state import GameStateManager, get_state_manager


class GameEngine:
    """游戏引擎"""

    def __init__(self):
        """初始化游戏引擎"""
        self.levels: List[Level] = []
        self.current_level: Optional[Level] = None
        self.state_manager = get_state_manager()
        self.rules_data: Dict = {}

        # 加载关卡数据
        self._load_levels()

        # 加载规则数据
        self._load_rules()

    def _load_levels(self):
        """从文件加载关卡数据"""
        project_root = Path(__file__).parent.parent
        levels_path = project_root / "data" / "levels.json"

        if not levels_path.exists():
            raise FileNotFoundError(f"关卡文件不存在: {levels_path}")

        with open(levels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.levels = [Level.model_validate(l) for l in data.get('levels', [])]

    def _load_rules(self):
        """加载药品互斥规则"""
        project_root = Path(__file__).parent.parent
        rules_path = project_root / "data" / "drug_rules.json"

        if rules_path.exists():
            with open(rules_path, 'r', encoding='utf-8') as f:
                self.rules_data = json.load(f)

    def get_total_levels(self) -> int:
        """获取总关卡数"""
        return len(self.levels)

    def get_level(self, level_number: int) -> Optional[Level]:
        """
        获取指定关卡

        Args:
            level_number: 关卡号（从1开始）

        Returns:
            Level对象或None
        """
        for level in self.levels:
            if level.level_number == level_number:
                return level
        return None

    def load_level(self, level_number: int) -> bool:
        """
        加载指定关卡

        Args:
            level_number: 关卡号（从1开始）

        Returns:
            是否加载成功
        """
        level = self.get_level(level_number)
        if level:
            self.current_level = level
            self.state_manager.set_level(level_number)
            return True
        return False

    def get_current_level(self) -> Optional[Level]:
        """获取当前关卡"""
        return self.current_level

    def check_answer(self, drug_name: str) -> Tuple[bool, str]:
        """
        检查药品是否可添加到处方

        Args:
            drug_name: 药品名称

        Returns:
            (是否正确, 说明信息)
            正确：选择了可添加的药品，或正确识别了互斥药品
        """
        if not self.current_level:
            return False, "无当前关卡"

        # 检查是否在correct_add中（选择了可以添加的药品）
        if drug_name in self.current_level.correct_add:
            return True, "正确：该药品可以添加到同一处方"

        # 检查是否在correct_conflict中（正确识别了互斥药品）
        if drug_name in self.current_level.correct_conflict:
            return True, f"正确：该药品与当前处方存在互斥或禁忌"

        # 如果不在任何列表中，按错误处理
        return False, "未知药品或不属于当前关卡范围"

    def submit_answer(self, drug_name: str) -> Tuple[bool, str]:
        """
        提交答案并更新状态

        Args:
            drug_name: 药品名称

        Returns:
            (是否正确, 说明信息)
        """
        is_correct, message = self.check_answer(drug_name)

        # 检查是否选择了互斥药品（即使正确识别，也需要警告）
        is_conflict_drug = (self.current_level and
                           drug_name in self.current_level.correct_conflict)

        # 记录答题结果
        self.state_manager.record_answer(is_correct)

        if is_correct:
            # 计算得分
            score = self.current_level.score if self.current_level else 10
            self.state_manager.add_score(score)
            self.state_manager.complete_level(self.current_level.level_number)

            # 如果选择了互斥药品，即使正确识别了，也扣除生命值作为惩罚
            if is_conflict_drug:
                if not self.state_manager.lose_health():
                    return False, "游戏结束"
                message = message + "（警告：选择了互斥药品，扣除1点生命）"
        else:
            # 错误回答，扣除生命值
            if not self.state_manager.lose_health():
                return False, "游戏结束"

        return is_correct, message

    def submit_batch(self, add_drugs: List[str], conflict_drugs: List[str]) -> Tuple[bool, str]:
        """
        批量提交答案（用于卡组构建模式）

        Args:
            add_drugs: 认为是可添加的药品列表
            conflict_drugs: 认为是互斥的药品列表

        Returns:
            (是否全部正确, 说明信息)
        """
        if not self.current_level:
            return False, "无当前关卡"

        all_correct = True
        errors = []

        # 检查应添加的药品
        for drug in self.current_level.correct_add:
            if drug not in add_drugs:
                all_correct = False
                errors.append(f"遗漏：{drug} 应该被添加到处方")

        # 检查应互斥的药品
        for drug in self.current_level.correct_conflict:
            if drug not in conflict_drugs:
                all_correct = False
                errors.append(f"遗漏：{drug} 应该被标记为互斥")

        # 检查不应添加的药品是否被错误选择
        for drug in add_drugs:
            if drug not in self.current_level.correct_add:
                all_correct = False
                errors.append(f"错误选择：{drug} 不应添加到处方")

        for drug in conflict_drugs:
            if drug not in self.current_level.correct_conflict:
                all_correct = False
                errors.append(f"错误标记：{drug} 不是互斥药品")

        if all_correct:
            score = self.current_level.score if self.current_level else 10
            self.state_manager.add_score(score)
            self.state_manager.complete_level(self.current_level.level_number)
            return True, "全部正确！"
        else:
            self.state_manager.lose_health()
            return False, "\n".join(errors)

    def next_level(self) -> Optional[Level]:
        """
        进入下一关

        Returns:
            下一关的Level对象或None
        """
        if not self.current_level:
            return None

        next_level_number = self.current_level.level_number + 1
        if next_level_number <= self.get_total_levels():
            self.load_level(next_level_number)
            return self.current_level
        return None

    def is_level_completed(self, level_number: int) -> bool:
        """检查关卡是否已完成"""
        return self.state_manager.is_level_completed(level_number)

    def get_progress(self) -> Tuple[int, int]:
        """
        获取游戏进度

        Returns:
            (已完成关卡数, 总关卡数)
        """
        completed = self.state_manager.get_completed_count()
        total = self.get_total_levels()
        return completed, total

    def get_score(self) -> int:
        """获取当前得分"""
        return self.state_manager.get_score()

    def get_health(self) -> int:
        """获取当前生命值"""
        return self.state_manager.get_health()

    def is_game_over(self) -> bool:
        """检查游戏是否结束"""
        return self.state_manager.is_game_over()

    def reset_game(self):
        """重置游戏"""
        self.state_manager.reset()
        self.current_level = None

    def get_explanation(self, drug_name: str) -> str:
        """
        获取药品互斥说明

        Args:
            drug_name: 药品名称

        Returns:
            互斥说明
        """
        if not self.current_level:
            return ""

        if drug_name in self.current_level.correct_conflict:
            return self.current_level.explanation

        return ""

    def get_hint(self) -> str:
        """获取当前关卡提示"""
        if self.current_level:
            return self.current_level.hint
        return ""

    def get_difficulty(self) -> str:
        """获取当前难度"""
        return self.state_manager.get_difficulty()

    def set_difficulty(self, difficulty: str):
        """设置难度"""
        self.state_manager.set_difficulty(difficulty)

    def get_statistics(self) -> Dict:
        """
        获取游戏统计信息

        Returns:
            统计数据字典
        """
        state = self.state_manager.get_state()
        return {
            "total_played": state.total_played,
            "correct_answers": state.correct_answers,
            "wrong_answers": state.wrong_answers,
            "accuracy": self.state_manager.get_accuracy(),
            "score": state.score,
            "completed_levels": state.completed_levels,
            "current_level": state.current_level,
            "health": state.health,
            "difficulty": state.difficulty
        }


# 全局引擎实例
_engine: Optional[GameEngine] = None


def get_engine() -> GameEngine:
    """获取全局游戏引擎实例"""
    global _engine
    if _engine is None:
        _engine = GameEngine()
    return _engine