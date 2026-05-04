"""
学习报告生成器
游戏结束后生成Markdown格式学习报告，包含通关情况、薄弱规则、建议复习项
"""
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from game.state import get_state_manager


class LearningReportGenerator:
    """学习报告生成器"""

    def __init__(self, output_path: str = None):
        """
        初始化学习报告生成器

        Args:
            output_path: 报告输出路径
        """
        if output_path is None:
            project_root = Path(__file__).parent.parent
            output_path = project_root / "data" / "learning_report.md"

        self.output_path = Path(output_path)

    def generate(self, engine_stats: Dict = None) -> str:
        """
        生成学习报告

        Args:
            engine_stats: 游戏引擎统计信息

        Returns:
            报告文件路径
        """
        state_manager = get_state_manager()
        state = state_manager.get_state()

        # 构建报告内容
        report_lines = []

        # 标题
        report_lines.append("# 处方合规学习报告")
        report_lines.append("")
        report_lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

        # 学习概览
        report_lines.append("## 学习概览")
        report_lines.append("")
        report_lines.append(f"| 指标 | 数值 |")
        report_lines.append(f"|------|------|")
        report_lines.append(f"| 总得分 | {state.score} |")
        report_lines.append(f"| 通关关卡 | {len(state.completed_levels)} |")
        report_lines.append(f"| 总答题数 | {state.total_played} |")
        report_lines.append(f"| 正确数 | {state.correct_answers} |")
        report_lines.append(f"| 错误数 | {state.wrong_answers} |")
        report_lines.append(f"| 正确率 | {state_manager.get_accuracy()*100:.1f}% |")
        report_lines.append(f"| 当前难度 | {state.difficulty} |")
        report_lines.append("")

        # 关卡完成情况
        report_lines.append("## 关卡完成情况")
        report_lines.append("")
        if state.completed_levels:
            report_lines.append("### 已通关关卡")
            report_lines.append("")
            for level_id in sorted(state.completed_levels):
                report_lines.append(f"- [x] 第 {level_id} 关")
            report_lines.append("")
        else:
            report_lines.append("暂无通关记录。")
            report_lines.append("")

        # 薄弱知识点
        report_lines.append("## 薄弱知识点")
        report_lines.append("")
        report_lines.append("建议复习以下药品互斥规则：")
        report_lines.append("")

        # 生成薄弱知识点建议
        weak_areas = self._identify_weak_areas(engine_stats)
        for area in weak_areas:
            report_lines.append(f"- **{area}**")

        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

        # 学习建议
        report_lines.append("## 学习建议")
        report_lines.append("")
        report_lines.append("1. **理解药理基础**：熟悉各类药物的作用机制和代谢途径")
        report_lines.append("2. **注意风险等级**：高风险互斥必须牢记")
        report_lines.append("3. **多做练习**：通过游戏反复练习，加深记忆")
        report_lines.append("4. **结合临床**：将规则与实际医疗场景结合理解")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")
        report_lines.append("*本报告由处方合规套装谜题器自动生成*")

        # 写入文件
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))

        return str(self.output_path)

    def _identify_weak_areas(self, engine_stats: Dict = None) -> List[str]:
        """
        识别薄弱知识点

        Args:
            engine_stats: 游戏引擎统计信息

        Returns:
            薄弱知识点列表
        """
        # 基于错误答题推断薄弱知识点
        weak_areas = []

        state_manager = get_state_manager()
        state = state_manager.get_state()

        # 如果正确率低于60%，建议加强学习
        accuracy = state_manager.get_accuracy()
        if accuracy < 0.6:
            weak_areas.extend([
                "ACEI + ARB 类药物联用风险",
                "喹诺酮类与茶碱类相互作用",
                "华法林与抗血小板药联用出血风险",
                "5-羟色胺综合征（SSRIs + MAOIs等）",
                "糖尿病用药与造影剂",
            ])
        elif accuracy < 0.8:
            weak_areas.extend([
                "免疫抑制剂血药浓度监测",
                "碳酸锂治疗窗与利尿剂影响",
                "帕金森病用药禁忌"
            ])
        else:
            weak_areas.append("整体表现良好，建议继续练习高难度关卡")

        return weak_areas

    def get_report_content(self) -> str:
        """
        获取报告内容

        Returns:
            报告内容字符串
        """
        if self.output_path.exists():
            with open(self.output_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""


def generate_learning_report(engine_stats: Dict = None) -> str:
    """
    生成学习报告

    Args:
        engine_stats: 游戏引擎统计信息

    Returns:
        报告文件路径
    """
    generator = LearningReportGenerator()
    return generator.generate(engine_stats)


def get_learning_report() -> str:
    """
    获取学习报告内容

    Returns:
        报告内容
    """
    generator = LearningReportGenerator()
    return generator.get_report_content()