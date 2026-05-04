"""药品互斥规则数据模型

定义药品互斥规则的数据结构，包括：
- DrugRule: 单条互斥规则
- DrugInteraction: 药品相互作用
- RiskLevel: 风险等级枚举
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """风险等级枚举"""
    LOW = "low"           # 低风险 - 一般性提示
    MEDIUM = "medium"     # 中风险 - 需要注意
    HIGH = "high"         # 高风险 - 禁忌或严重
    CRITICAL = "critical" # 极高风险 - 绝对禁忌


class DrugRule(BaseModel):
    """药品互斥规则

    表示两条药品之间的互斥关系

    Attributes:
        drug_a: 药品A名称
        drug_b: 药品B名称（与药品A互斥）
        reason: 互斥原因说明
        risk_level: 风险等级
        category: 互斥分类（如：同类药物叠加、药物相互作用等）
    """
    drug_a: str = Field(..., description="药品A名称")
    drug_b: str = Field(..., description="药品B名称（与药品A互斥）")
    reason: str = Field(..., description="互斥原因说明")
    risk_level: RiskLevel = Field(..., description="风险等级")
    category: str = Field(..., description="互斥分类")

    class Config:
        use_enum_values = True


class DrugInteraction(BaseModel):
    """药品相互作用

    表示一条完整的药品相互作用记录，可以包含多条互斥规则

    Attributes:
        id: 规则唯一标识符
        drug_name: 药品名称
        interactions: 与该药品互斥的所有药品列表
        warnings: 额外的警告信息
    """
    id: str = Field(..., description="规则唯一标识符")
    drug_name: str = Field(..., description="药品名称")
    interactions: List[DrugRule] = Field(default_factory=list, description="互斥药品列表")
    warnings: List[str] = Field(default_factory=list, description="额外警告信息")


class ContraindicationRule(BaseModel):
    """禁忌规则

    表示更复杂的禁忌情况，包含多条相关规则

    Attributes:
        id: 规则ID
        name: 规则名称
        description: 规则描述
        applicable_diagnoses: 适用诊断列表
        restricted_drugs: 限制药品列表
        alternative_drugs: 替代药品建议
        severity: 严重程度
    """
    id: str = Field(..., description="规则ID")
    name: str = Field(..., description="规则名称")
    description: str = Field(..., description="规则描述")
    applicable_diagnoses: List[str] = Field(default_factory=list, description="适用诊断列表")
    restricted_drugs: List[str] = Field(default_factory=list, description="限制药品列表")
    alternative_drugs: List[str] = Field(default_factory=list, description="替代药品建议")
    severity: RiskLevel = Field(..., description="严重程度")

    class Config:
        use_enum_values = True


class DrugDatabase(BaseModel):
    """药品数据库

    包含所有药品互斥规则的集合

    Attributes:
        version: 数据库版本
        last_updated: 最后更新时间
        interactions: 所有相互作用列表
        contraindications: 所有禁忌规则列表
    """
    version: str = Field(default="1.0.0", description="数据库版本")
    last_updated: str = Field(..., description="最后更新时间")
    interactions: List[DrugInteraction] = Field(default_factory=list, description="所有相互作用列表")
    contraindications: List[ContraindicationRule] = Field(default_factory=list, description="所有禁忌规则列表")

    def get_conflict_drugs(self, drug_name: str) -> List[DrugRule]:
        """获取与指定药品互斥的所有药品

        Args:
            drug_name: 药品名称

        Returns:
            互斥药品规则列表
        """
        conflicts = []
        for interaction in self.interactions:
            if interaction.drug_name == drug_name:
                conflicts.extend(interaction.interactions)
        return conflicts

    def is_conflict(self, drug_a: str, drug_b: str) -> bool:
        """检查两条药品是否互斥

        Args:
            drug_a: 药品A名称
            drug_b: 药品B名称

        Returns:
            是否互斥
        """
        for interaction in self.interactions:
            if interaction.drug_name == drug_a:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_b:
                        return True
            if interaction.drug_name == drug_b:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_a:
                        return True
        return False

    def get_conflict_reason(self, drug_a: str, drug_b: str) -> Optional[str]:
        """获取两条药品互斥的原因

        Args:
            drug_a: 药品A名称
            drug_b: 药品B名称

        Returns:
            互斥原因，如果不存在互斥关系则返回None
        """
        for interaction in self.interactions:
            if interaction.drug_name == drug_a:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_b:
                        return rule.reason
            if interaction.drug_name == drug_b:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_a:
                        return rule.reason
        return None

    def get_risk_level(self, drug_a: str, drug_b: str) -> Optional[RiskLevel]:
        """获取两条药品互斥的风险等级

        Args:
            drug_a: 药品A名称
            drug_b: 药品B名称

        Returns:
            风险等级，如果不存在互斥关系则返回None
        """
        for interaction in self.interactions:
            if interaction.drug_name == drug_a:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_b:
                        return rule.risk_level
            if interaction.drug_name == drug_b:
                for rule in interaction.interactions:
                    if rule.drug_b == drug_a:
                        return rule.risk_level
        return None