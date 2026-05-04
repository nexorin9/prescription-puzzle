"""规则加载器

从 JSON 文件加载药品互斥规则，支持规则验证和冲突检测
"""

import json
from pathlib import Path
from typing import List, Optional, Tuple

from rules.models import (
    DrugDatabase,
    DrugInteraction,
    DrugRule,
    ContraindicationRule,
    RiskLevel,
)


class RuleValidationError(Exception):
    """规则验证错误"""
    pass


class ConflictDetectionError(Exception):
    """冲突检测错误"""
    pass


def load_drug_rules(json_path: str) -> DrugDatabase:
    """从 JSON 文件加载药品互斥规则

    Args:
        json_path: JSON 文件路径

    Returns:
        DrugDatabase 对象

    Raises:
        RuleValidationError: 规则格式验证失败
        json.JSONDecodeError: JSON 解析失败
    """
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"规则文件不存在: {json_path}")

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return DrugDatabase(**data)


def validate_rule(rule_data: dict) -> Tuple[bool, List[str]]:
    """验证单条规则数据的有效性

    Args:
        rule_data: 规则数据字典

    Returns:
        (是否有效, 错误信息列表)
    """
    errors = []

    # 必填字段检查
    required_fields = ['drug_a', 'drug_b', 'reason', 'risk_level', 'category']
    for field in required_fields:
        if field not in rule_data:
            errors.append(f"缺少必填字段: {field}")

    # 风险等级检查
    valid_risk_levels = [e.value for e in RiskLevel]
    if 'risk_level' in rule_data and rule_data['risk_level'] not in valid_risk_levels:
        errors.append(f"无效的风险等级: {rule_data['risk_level']}，有效值为: {valid_risk_levels}")

    # 药品名称非空检查
    if 'drug_a' in rule_data and not rule_data['drug_a'].strip():
        errors.append("药品A名称不能为空")
    if 'drug_b' in rule_data and not rule_data['drug_b'].strip():
        errors.append("药品B名称不能为空")

    return (len(errors) == 0, errors)


def validate_interaction(interaction_data: dict) -> Tuple[bool, List[str]]:
    """验证药品相互作用数据的有效性

    Args:
        interaction_data: 相互作用数据字典

    Returns:
        (是否有效, 错误信息列表)
    """
    errors = []

    # 必填字段检查
    if 'id' not in interaction_data:
        errors.append("缺少必填字段: id")
    if 'drug_name' not in interaction_data:
        errors.append("缺少必填字段: drug_name")
    if 'interactions' not in interaction_data:
        errors.append("缺少必填字段: interactions")

    # interactions 格式检查
    if 'interactions' in interaction_data:
        if not isinstance(interaction_data['interactions'], list):
            errors.append("interactions 必须是列表")
        else:
            for idx, rule in enumerate(interaction_data['interactions']):
                valid, rule_errors = validate_rule(rule)
                if not valid:
                    errors.append(f"规则 {idx}: {', '.join(rule_errors)}")

    return (len(errors) == 0, errors)


def detect_conflicts(database: DrugDatabase) -> List[dict]:
    """检测规则库中的冲突

    检测以下类型的冲突:
    1. 同一药品对的双向规则不一致
    2. 循环冲突（A与B互斥，B与C互斥，C与A互斥）

    Args:
        database: 药品数据库

    Returns:
        冲突信息列表，每项包含冲突类型和涉及药品
    """
    conflicts = []

    # 构建互斥关系图
    conflict_graph = {}  # drug -> set of conflicting drugs

    for interaction in database.interactions:
        drug_name = interaction.drug_name
        if drug_name not in conflict_graph:
            conflict_graph[drug_name] = set()

        for rule in interaction.interactions:
            conflict_graph[drug_name].add(rule.drug_b)

            # 检查双向规则的一致性
            for other_interaction in database.interactions:
                if other_interaction.drug_name == rule.drug_b:
                    for other_rule in other_interaction.interactions:
                        if other_rule.drug_b == drug_name:
                            # 找到反向规则，检查原因是否一致
                            if rule.reason != other_rule.reason:
                                conflicts.append({
                                    'type': 'inconsistent_reason',
                                    'drug_pair': (drug_name, rule.drug_b),
                                    'reason_a': rule.reason,
                                    'reason_b': other_rule.reason,
                                })

    # 检测循环冲突 - 使用简单的DFS
    def find_cycle(graph: dict, start: str) -> Optional[List[str]]:
        """检测从start开始的循环"""
        visited = set()
        stack = [(start, [start])]

        while stack:
            node, path = stack.pop()
            if node in visited:
                continue
            visited.add(node)

            if node in graph:
                for neighbor in graph[node]:
                    if neighbor in path:
                        # 找到循环
                        idx = path.index(neighbor)
                        return path[idx:] + [neighbor]
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor]))
        return None

    for drug in conflict_graph:
        cycle = find_cycle(conflict_graph, drug)
        if cycle:
            conflicts.append({
                'type': 'circular_conflict',
                'cycle': cycle,
            })
            break  # 只报告第一个循环

    return conflicts


def validate_database(database: DrugDatabase) -> Tuple[bool, List[str]]:
    """验证整个药品数据库的有效性

    Args:
        database: 药品数据库

    Returns:
        (是否有效, 错误信息列表)
    """
    errors = []

    # 检查 interactions 列表
    if not database.interactions:
        errors.append("相互作用列表为空")
    else:
        seen_ids = set()
        for interaction in database.interactions:
            if not interaction.id:
                errors.append(f"相互作用缺少ID")
            elif interaction.id in seen_ids:
                errors.append(f"重复的相互作用ID: {interaction.id}")
            else:
                seen_ids.add(interaction.id)

            valid, interaction_errors = validate_interaction(interaction.model_dump())
            if not valid:
                errors.extend([f"{interaction.id or 'unknown'}: {e}" for e in interaction_errors])

    # 检测冲突
    conflicts = detect_conflicts(database)
    if conflicts:
        for conflict in conflicts:
            if conflict['type'] == 'inconsistent_reason':
                errors.append(
                    f"规则原因不一致: {conflict['drug_pair'][0]} <-> {conflict['drug_pair'][1]}: "
                    f"A说: {conflict['reason_a']}, B说: {conflict['reason_b']}"
                )

    return (len(errors) == 0, errors)


def get_interaction_count(database: DrugDatabase) -> int:
    """获取数据库中的规则总数

    Args:
        database: 药品数据库

    Returns:
        互斥规则总数
    """
    count = 0
    for interaction in database.interactions:
        count += len(interaction.interactions)
    return count


def search_rules(database: DrugDatabase, keyword: str) -> List[DrugInteraction]:
    """搜索包含关键词的药品规则

    Args:
        database: 药品数据库
        keyword: 搜索关键词

    Returns:
        匹配的药品相互作用列表
    """
    keyword_lower = keyword.lower()
    results = []

    for interaction in database.interactions:
        if keyword_lower in interaction.drug_name.lower():
            results.append(interaction)
        else:
            for rule in interaction.interactions:
                if (keyword_lower in rule.drug_b.lower() or
                    keyword_lower in rule.reason.lower() or
                    keyword_lower in rule.category.lower()):
                    results.append(interaction)
                    break

    return results