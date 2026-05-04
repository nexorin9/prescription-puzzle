"""关卡数据结构

定义游戏关卡的数据结构，包括：
- Level: 关卡数据模型
- PatientProfile: 患者信息
- LevelResult: 关卡结果
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class Difficulty(str, Enum):
    """难度等级"""
    EASY = "easy"       # 简单
    NORMAL = "normal"   # 普通
    HARD = "hard"       # 困难
    VERY_HARD = "very_hard"  # 极难


class LevelResult(BaseModel):
    """关卡结果

    记录玩家完成关卡后的结果

    Attributes:
        level_id: 关卡ID
        correct: 是否正确
        selected_drug: 玩家选择的药品
        is_conflict: 是否互斥
        explanation: 解析说明
        score_delta: 得分变化
        time_used: 用时（秒）
    """
    level_id: str = Field(..., description="关卡ID")
    correct: bool = Field(..., description="是否正确")
    selected_drug: str = Field(..., description="玩家选择的药品")
    is_conflict: bool = Field(..., description="是否互斥（正确答案）")
    explanation: str = Field(..., description="解析说明")
    score_delta: int = Field(default=0, description="得分变化")
    time_used: float = Field(default=0.0, description="用时（秒）")


class PatientProfile(BaseModel):
    """患者信息

    描述关卡中的患者情境

    Attributes:
        age: 年龄
        gender: 性别
        diagnosis: 诊断
        chief_complaint: 主诉
        past_history: 既往史
        department: 科室
    """
    age: int = Field(..., description="年龄")
    gender: str = Field(..., description="性别（男/女）")
    diagnosis: str = Field(..., description="诊断")
    chief_complaint: Optional[str] = Field(None, description="主诉")
    past_history: List[str] = Field(default_factory=list, description="既往史")
    department: Optional[str] = Field(None, description="科室")


class Level(BaseModel):
    """关卡数据模型

    表示一个游戏关卡，包含患者信息和药品选择情境

    Attributes:
        level_id: 关卡唯一标识符
        level_number: 关卡编号（第几关）
        title: 关卡标题
        description: 关卡描述
        difficulty: 难度等级
        patient: 患者信息
        selected_drugs: 已选药品列表（处方中已有的药品）
        available_drugs: 可选药品列表（玩家可以选择的药品）
        correct_add: 正确答案列表（可以添加到同一处方的药品）
        correct_conflict: 正确答案列表（与已选药品互斥的药品）
        explanation: 解析说明
        hint: 提示信息
        time_limit: 时间限制（秒），0表示无限制
        score: 通关基础分数
    """
    level_id: str = Field(..., description="关卡唯一标识符")
    level_number: int = Field(..., description="关卡编号")
    title: str = Field(..., description="关卡标题")
    description: str = Field(..., description="关卡描述")
    difficulty: Difficulty = Field(default=Difficulty.NORMAL, description="难度等级")
    patient: PatientProfile = Field(..., description="患者信息")
    selected_drugs: List[str] = Field(..., description="已选药品列表")
    available_drugs: List[str] = Field(..., description="可选药品列表")
    correct_add: List[str] = Field(..., description="正确答案：可以添加的药品")
    correct_conflict: List[str] = Field(..., description="正确答案：互斥的药品")
    explanation: str = Field(..., description="解析说明")
    hint: Optional[str] = Field(None, description="提示信息")
    time_limit: int = Field(default=0, description="时间限制（秒），0表示无限制")
    score: int = Field(default=10, description="通关基础分数")

    class Config:
        use_enum_values = True

    def check_answer(self, drug: str) -> tuple[bool, bool]:
        """检查答案

        Args:
            drug: 玩家选择的药品

        Returns:
            (是否正确, 是否互斥)
        """
        is_add = drug in self.correct_add
        is_conflict = drug in self.correct_conflict
        # 正确：选择了可添加的，或选择了互斥的
        return (is_add or is_conflict, is_conflict if is_conflict else is_add)

    def get_explanation(self, drug: str) -> str:
        """获取解析

        Args:
            drug: 选择的药品

        Returns:
            解析说明
        """
        if drug in self.correct_add:
            return f"{drug} 可以与当前处方中的药品共同使用。"
        elif drug in self.correct_conflict:
            return self.explanation
        else:
            return f"选项无效：{drug} 不在可选范围内。"