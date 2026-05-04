"""
游戏状态管理器
管理当前关卡、得分、血量（生命值）、已通过关卡列表、进度持久化
"""
import json
import os
from pathlib import Path
from typing import Optional, List, Dict
from dataclasses import dataclass, asdict, field


@dataclass
class SaveData:
    """存档数据模型"""
    state: 'GameState' = None
    timestamp: str = ""
    version: str = "1.0.0"

    def __post_init__(self):
        if self.state is None:
            self.state = GameState()
        if not self.timestamp:
            from datetime import datetime
            self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {
            "state": self.state.to_dict() if self.state else {},
            "timestamp": self.timestamp,
            "version": self.version
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'SaveData':
        state_data = data.get('state', {})
        state = GameState.from_dict(state_data) if state_data else GameState()
        return cls(
            state=state,
            timestamp=data.get('timestamp', ''),
            version=data.get('version', '1.0.0')
        )


@dataclass
class GameState:
    """游戏状态数据模型"""
    current_level: int = 1
    score: int = 0
    health: int = 3
    max_health: int = 3
    completed_levels: list = None
    total_played: int = 0
    correct_answers: int = 0
    wrong_answers: int = 0
    difficulty: str = "normal"  # easy, normal, hard

    def __post_init__(self):
        if self.completed_levels is None:
            self.completed_levels = []

    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'GameState':
        """从字典创建"""
        # 处理 None 值
        if data.get('completed_levels') is None:
            data['completed_levels'] = []
        return cls(**data)


class GameStateManager:
    """游戏状态管理器"""

    def __init__(self, save_path: Optional[str] = None):
        """
        初始化游戏状态管理器

        Args:
            save_path: 存档文件路径，默认为 data/game_state.json
        """
        if save_path is None:
            # 获取项目根目录
            project_root = Path(__file__).parent.parent
            save_path = project_root / "data" / "game_state.json"

        self.save_path = Path(save_path)
        self.state = GameState()

    def load(self) -> bool:
        """
        从文件加载游戏状态

        Returns:
            是否加载成功
        """
        if not self.save_path.exists():
            return False

        try:
            with open(self.save_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.state = GameState.from_dict(data)
            return True
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            # 存档损坏，返回默认状态
            return False

    def save(self) -> bool:
        """
        保存游戏状态到文件

        Returns:
            是否保存成功
        """
        try:
            # 确保目录存在
            self.save_path.parent.mkdir(parents=True, exist_ok=True)

            with open(self.save_path, 'w', encoding='utf-8') as f:
                json.dump(self.state.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except (IOError, TypeError) as e:
            return False

    def reset(self):
        """重置游戏状态"""
        self.state = GameState()

    def get_state(self) -> GameState:
        """获取当前游戏状态"""
        return self.state

    def set_level(self, level: int):
        """设置当前关卡"""
        self.state.current_level = level

    def add_score(self, points: int):
        """添加分数"""
        self.state.score += points

    def get_score(self) -> int:
        """获取当前分数"""
        return self.state.score

    def lose_health(self) -> bool:
        """
        扣除一条命

        Returns:
            是否还有命剩余（True = 游戏继续，False = 游戏结束）
        """
        self.state.health -= 1
        return self.state.health > 0

    def add_health(self, amount: int = 1):
        """增加生命值（不超过最大值）"""
        self.state.health = min(self.state.health + amount, self.state.max_health)

    def get_health(self) -> int:
        """获取当前生命值"""
        return self.state.health

    def is_game_over(self) -> bool:
        """检查游戏是否结束"""
        return self.state.health <= 0

    def complete_level(self, level_id: int):
        """标记关卡为已完成"""
        if level_id not in self.state.completed_levels:
            self.state.completed_levels.append(level_id)

    def is_level_completed(self, level_id: int) -> bool:
        """检查关卡是否已完成"""
        return level_id in self.state.completed_levels

    def get_completed_count(self) -> int:
        """获取已完成关卡数"""
        return len(self.state.completed_levels)

    def record_answer(self, correct: bool):
        """记录答题结果"""
        self.state.total_played += 1
        if correct:
            self.state.correct_answers += 1
        else:
            self.state.wrong_answers += 1

    def get_accuracy(self) -> float:
        """计算正确率"""
        if self.state.total_played == 0:
            return 0.0
        return self.state.correct_answers / self.state.total_played

    def set_difficulty(self, difficulty: str):
        """设置难度"""
        if difficulty in ["easy", "normal", "hard"]:
            self.state.difficulty = difficulty

    def get_difficulty(self) -> str:
        """获取当前难度"""
        return self.state.difficulty

    def has_save_data(self) -> bool:
        """检查是否有存档"""
        return self.save_path.exists()

    def delete_save(self) -> bool:
        """删除存档"""
        try:
            if self.save_path.exists():
                self.save_path.unlink()
            self.reset()
            return True
        except IOError:
            return False


# 全局实例
_state_manager: Optional[GameStateManager] = None


def get_state_manager() -> GameStateManager:
    """获取全局游戏状态管理器实例"""
    global _state_manager
    if _state_manager is None:
        _state_manager = GameStateManager()
    return _state_manager