"""
规则说明模块
展示药品互斥规则库的使用说明、禁忌原因解释、风险等级说明
"""
import json
from pathlib import Path
from typing import List, Dict, Optional


class Rule:
    """规则数据模型"""
    def __init__(self, drug_a: str, drug_b: str, reason: str, risk_level: str, category: str = ""):
        self.drug_a = drug_a
        self.drug_b = drug_b
        self.reason = reason
        self.risk_level = risk_level  # high, medium, low
        self.category = category  # 药理互斥, 代谢相互作用, 不良反应叠加, 治疗方案冲突

    def to_dict(self) -> dict:
        return {
            "drug_a": self.drug_a,
            "drug_b": self.drug_b,
            "reason": self.reason,
            "risk_level": self.risk_level,
            "category": self.category
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Rule':
        return cls(
            drug_a=data.get('drug_a', ''),
            drug_b=data.get('drug_b', ''),
            reason=data.get('reason', ''),
            risk_level=data.get('risk_level', 'medium'),
            category=data.get('category', '')
        )


class RulesBrowser:
    """规则浏览器"""

    def __init__(self, rules_path: Optional[str] = None):
        """
        初始化规则浏览器

        Args:
            rules_path: 规则文件路径
        """
        if rules_path is None:
            project_root = Path(__file__).parent.parent
            rules_path = project_root / "data" / "drug_rules.json"

        self.rules_path = Path(rules_path)
        self.rules: List[Rule] = []
        self._load_rules()

    def _load_rules(self):
        """加载规则数据"""
        if not self.rules_path.exists():
            return

        with open(self.rules_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        rules_data = data.get('rules', [])
        self.rules = [Rule.from_dict(r) for r in rules_data]

    def get_rules_by_drug(self, drug_name: str) -> List[Rule]:
        """
        获取与指定药品相关的规则

        Args:
            drug_name: 药品名称

        Returns:
            相关规则列表
        """
        result = []
        for rule in self.rules:
            if drug_name.lower() in [rule.drug_a.lower(), rule.drug_b.lower()]:
                result.append(rule)
        return result

    def get_rules_by_risk_level(self, risk_level: str) -> List[Rule]:
        """
        获取指定风险等级的规则

        Args:
            risk_level: 风险等级 (high, medium, low)

        Returns:
            规则列表
        """
        return [r for r in self.rules if r.risk_level == risk_level]

    def get_rules_by_category(self, category: str) -> List[Rule]:
        """
        获取指定类别的规则

        Args:
            category: 规则类别

        Returns:
            规则列表
        """
        return [r for r in self.rules if r.category == category]

    def get_categories(self) -> List[str]:
        """获取所有规则类别"""
        categories = set()
        for rule in self.rules:
            if rule.category:
                categories.add(rule.category)
        return sorted(list(categories))

    def get_drugs(self) -> List[str]:
        """获取所有涉及到的药品"""
        drugs = set()
        for rule in self.rules:
            drugs.add(rule.drug_a)
            drugs.add(rule.drug_b)
        return sorted(list(drugs))

    def search_rules(self, keyword: str) -> List[Rule]:
        """
        搜索规则

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的规则列表
        """
        keyword = keyword.lower()
        result = []
        for rule in self.rules:
            if (keyword in rule.drug_a.lower() or
                keyword in rule.drug_b.lower() or
                keyword in rule.reason.lower() or
                keyword in rule.category.lower()):
                result.append(rule)
        return result

    def get_rule_count(self) -> int:
        """获取规则总数"""
        return len(self.rules)

    def get_risk_summary(self) -> Dict[str, int]:
        """获取风险等级统计"""
        return {
            'high': len(self.get_rules_by_risk_level('high')),
            'medium': len(self.get_rules_by_risk_level('medium')),
            'low': len(self.get_rules_by_risk_level('low'))
        }

    def format_rule_for_display(self, rule: Rule) -> str:
        """
        格式化规则用于显示

        Args:
            rule: 规则对象

        Returns:
            格式化的字符串
        """
        risk_icon = {
            'high': '⚠',
            'medium': '⚡',
            'low': '○'
        }.get(rule.risk_level, '?')

        return f"{risk_icon} {rule.drug_a} + {rule.drug_b}\n   原因: {rule.reason}"

    def get_all_rules_formatted(self) -> List[str]:
        """获取所有格式化的规则"""
        return [self.format_rule_for_display(r) for r in self.rules]


# 全局实例
_browser: Optional[RulesBrowser] = None


def get_rules_browser() -> RulesBrowser:
    """获取全局规则浏览器实例"""
    global _browser
    if _browser is None:
        _browser = RulesBrowser()
    return _browser


def browse_rules(keyword: str = None, risk_level: str = None, category: str = None) -> List[str]:
    """
    浏览规则

    Args:
        keyword: 搜索关键词
        risk_level: 风险等级
        category: 规则类别

    Returns:
        格式化的规则列表
    """
    browser = get_rules_browser()

    if keyword:
        rules = browser.search_rules(keyword)
    elif risk_level:
        rules = browser.get_rules_by_risk_level(risk_level)
    elif category:
        rules = browser.get_rules_by_category(category)
    else:
        rules = browser.rules

    return [browser.format_rule_for_display(r) for r in rules]


def get_rules_for_drug(drug_name: str) -> List[str]:
    """
    获取与药品相关的规则

    Args:
        drug_name: 药品名称

    Returns:
        格式化的规则列表
    """
    browser = get_rules_browser()
    rules = browser.get_rules_by_drug(drug_name)
    return [browser.format_rule_for_display(r) for r in rules]