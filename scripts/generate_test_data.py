"""
测试数据生成器
自动生成随机关卡用于测试规则引擎
"""
import json
import random
from pathlib import Path
from typing import List, Dict
import sys

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 常见药品列表
DRUGS = [
    "卡托普利", "厄贝沙坦", "螺内酯", "氢氯噻嗪", "硝苯地平", "美托洛尔",
    "甲巯咪唑", "复方碘溶液", "左甲状腺素钠", "普萘洛尔", "维生素B12",
    "左氧氟沙星", "氨茶碱", "多索茶碱", "头孢克肟", "氯化钠注射液",
    "华法林", "阿司匹林", "氯吡格雷", "维生素K", "人参", "胺碘酮",
    "二甲双胍", "碘造影剂", "头孢曲松", "西咪替丁", "胰岛素", "甲钴胺",
    "地高辛", "呋塞米", "氯化钾", "碳酸锂", "氢氯噻嗪", "布洛芬",
    "吗啡", "酒精", "氯丙嗪", "纳洛酮", "芬太尼透皮贴", "地塞米松",
    "环孢素", "酮康唑", "氟康唑", "氨基糖苷类", "他克莫司", "泼尼松",
    "奥美拉唑", "兰索拉唑", "泮托拉唑", "法莫替丁",
    "利福平", "对乙酰氨基酚", "水飞蓟素", "替诺福韦",
    "乌司他丁", "加贝酯",
    "司维拉姆", "骨化三醇", "蔗糖铁", "左卡尼汀",
    "甲磺酸多沙唑嗪", "阿夫唑嗪", "坦索罗辛",
    "度洛西汀", "非那雄胺", "依维莫司",
    "西地那非", "伐地那非", "他达拉非",
    "硝酸甘油", "单硝酸异山梨酯", "硝普钠",
    "胺碘酮", "利多卡因", "美西律", "普罗帕酮",
    "氢氯噻嗪", "呋塞米", "螺内酯", "氨苯蝶啶",
]

# 诊断列表
DIAGNOSES = [
    "原发性高血压", "心房颤动", "慢性心力衰竭", "支气管哮喘",
    "社区获得性肺炎", "胃溃疡", "2型糖尿病", "骨质疏松症",
    "类风湿关节炎", "系统性红斑狼疮", "慢性阻塞性肺疾病",
    "抑郁症", "焦虑症", "双相情感障碍", "帕金森病",
    "甲状腺功能亢进", "甲状腺功能减退", "痛风急性发作",
    "冠心病PCI术后", "脑梗死恢复期", "终末期肾病透析",
]

# 主诉列表
CHIEF_COMPLAINTS = [
    "头晕、头痛1周", "心悸、胸闷", "活动后气促、双下肢水肿",
    "发热、咳嗽、咳痰3天", "上腹痛、烧心", "血糖控制不佳",
    "腰背痛、身高下降", "双手近端指间关节肿痛伴晨僵",
    "面部红斑、关节痛", "气促、咳嗽咳痰多年",
    "情绪低落、失眠2月", "情绪波动、失眠",
    "静止性震颤、动作迟缓", "心悸、多汗、手抖2周",
    "乏力、怕冷、体重增加", "右足第一跖趾关节红肿热痛2天",
]

# 科室列表
DEPARTMENTS = [
    "心内科", "呼吸内科", "消化内科", "内分泌科",
    "神经内科", "精神科", "风湿免疫科", "肾内科",
    "骨科", "肿瘤科", "感染科", "泌尿外科",
]

# 既往史类别
PAST_HISTORY_TEMPLATES = [
    ["高血压病史5年", "吸烟史30年"],
    ["2型糖尿病史8年", "糖尿病肾病III期"],
    ["冠心病史10年", "心房颤动"],
    ["痛风史7年", "慢性肾功能不全"],
    ["甲状腺乳头状癌术后1月"],
    ["尿毒症透析2年", "继发性甲旁亢"],
    ["COPD史10年", "高血压"],
    ["哮喘史15年", "花粉过敏"],
]

# 互斥规则模板
CONFLICT_TEMPLATES = [
    ("ACEI/ARB联用", ["卡托普利", "厄贝沙坦"], ["螺内酯"], "ACEI与ARB联用可能增加低血压、肾功能损害和高钾血症风险"),
    ("喹诺酮+茶碱", ["左氧氟沙星"], ["氨茶碱", "多索茶碱"], "喹诺酮类可能增强茶碱类药物作用，增加中毒风险"),
    ("华法林+抗血小板", ["华法林"], ["阿司匹林", "氯吡格雷"], "华法林与抗血小板药联用增加出血风险"),
    ("二甲双胍+造影剂", ["二甲双胍"], ["碘造影剂"], "造影剂可能增加二甲双胍乳酸性酸中毒风险"),
    ("地高辛+胺碘酮", ["地高辛"], ["胺碘酮"], "胺碘酮增加地高辛血药浓度"),
    ("SSRI+MAOIs", ["西酞普兰"], ["单胺氧化酶抑制剂"], "SSRIs联用MAOIs可能引起5-羟色胺综合征"),
]


def generate_random_level(level_number: int, difficulty: str = "normal") -> Dict:
    """
    生成随机关卡

    Args:
        level_number: 关卡编号
        difficulty: 难度等级

    Returns:
        关卡数据字典
    """
    # 选择已选药品
    selected_drug = random.choice(DRUGS[:20])

    # 选择可选药品（包含一些可添加和互斥的）
    available = random.sample(DRUGS[20:40], min(5, 40 - 20))

    # 简单规则：选择一些明显互斥的
    correct_add = []
    correct_conflict = []

    for drug in available:
        if random.random() < 0.5:
            correct_add.append(drug)
        else:
            correct_conflict.append(drug)

    # 生成诊断和患者信息
    diagnosis = random.choice(DIAGNOSES)
    past_history = random.choice(PAST_HISTORY_TEMPLATES)

    level = {
        "level_id": f"random_{level_number:03d}",
        "level_number": level_number,
        "title": f"随机关卡 {level_number}",
        "description": f"患者诊断为{diagnosis}，请判断以下药品是否可同时使用。",
        "difficulty": difficulty,
        "patient": {
            "age": random.randint(35, 80),
            "gender": random.choice(["男", "女"]),
            "diagnosis": diagnosis,
            "chief_complaint": random.choice(CHIEF_COMPLAINTS),
            "past_history": past_history,
            "department": random.choice(DEPARTMENTS)
        },
        "selected_drugs": [selected_drug],
        "available_drugs": available,
        "correct_add": correct_add,
        "correct_conflict": correct_conflict,
        "explanation": f"根据药品互斥规则，{selected_drug}与某些药品可能存在相互作用。",
        "hint": "注意药品之间的相互作用",
        "time_limit": 60 if difficulty == "easy" else (90 if difficulty == "normal" else 120),
        "score": 10 if difficulty == "easy" else (15 if difficulty == "normal" else 20)
    }

    return level


def generate_test_levels(count: int = 5, difficulty: str = "normal") -> List[Dict]:
    """
    生成多个测试关卡

    Args:
        count: 关卡数量
        difficulty: 难度等级

    Returns:
        关卡列表
    """
    levels = []
    for i in range(count):
        level = generate_random_level(i + 1, difficulty)
        levels.append(level)
    return levels


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="生成测试关卡数据")
    parser.add_argument('-c', '--count', type=int, default=5, help='生成的关卡数量')
    parser.add_argument('-d', '--difficulty', choices=['easy', 'normal', 'hard'], default='normal', help='难度等级')
    parser.add_argument('-o', '--output', type=str, default=None, help='输出文件路径')

    args = parser.parse_args()

    # 生成关卡
    levels = generate_test_levels(args.count, args.difficulty)

    # 输出
    output_data = {
        "version": "1.0.0",
        "last_updated": "2026-04-27",
        "generated": True,
        "levels": levels
    }

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = Path(__file__).parent.parent / "data" / "test_levels.json"

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"已生成 {len(levels)} 个测试关卡")
    print(f"输出文件：{output_path}")


if __name__ == '__main__':
    main()