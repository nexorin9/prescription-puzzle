"""游戏模块

包含游戏核心逻辑：关卡、游戏引擎、状态管理
"""

from game.level import Level, PatientProfile, LevelResult
from game.state import GameState, SaveData
from game.engine import GameEngine

__all__ = [
    "Level",
    "PatientProfile",
    "LevelResult",
    "GameState",
    "SaveData",
    "GameEngine",
]