"""
每日挑战模式
每天随机抽取3关挑战，排行榜记录每日最佳成绩
"""
import json
import random
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict
from hashlib import md5


class DailyChallenge:
    """每日挑战管理器"""

    def __init__(self, levels: List, save_path: Optional[str] = None):
        """
        初始化每日挑战

        Args:
            levels: 关卡列表
            save_path: 保存路径
        """
        self.levels = levels
        if save_path is None:
            project_root = Path(__file__).parent.parent
            save_path = project_root / "data" / "daily_challenge.json"
        self.save_path = Path(save_path)
        self.daily_records: Dict[str, dict] = {}
        self._load_records()

    def _get_date_string(self, date: Optional[datetime] = None) -> str:
        """获取日期字符串"""
        if date is None:
            date = datetime.now()
        return date.strftime("%Y-%m-%d")

    def _hash_date(self, date_str: str, seed: str = "prescription-puzzle-daily") -> int:
        """使用日期生成确定性随机种子"""
        hash_str = f"{seed}-{date_str}"
        return int(md5(hash_str.encode()).hexdigest(), 16) % (2**31)

    def get_daily_levels(self, date: Optional[datetime] = None) -> List:
        """
        获取指定日期的每日关卡

        Args:
            date: 日期，默认为今天

        Returns:
            3个随机关卡
        """
        if date is None:
            date = datetime.now()

        # 使用日期作为种子，保证同一天结果一致
        seed = self._hash_date(self._get_date_string(date))
        rng = random.Random(seed)

        # 随机选择3个关卡（不重复）
        if len(self.levels) >= 3:
            selected = rng.sample(self.levels, 3)
        else:
            selected = self.levels * 3  # 如果关卡不足，重复使用

        return selected

    def get_daily_challenge(self) -> Dict:
        """
        获取今日挑战数据

        Returns:
            包含日期、关卡列表、是否已完成的字典
        """
        today = self._get_date_string()
        daily_levels = self.get_daily_levels()

        # 检查今日记录
        record = self.daily_records.get(today, {})
        completed = record.get('completed', False)
        best_score = record.get('best_score', 0)

        return {
            'date': today,
            'levels': [l.level_number for l in daily_levels],
            'completed': completed,
            'best_score': best_score,
            'level_data': daily_levels
        }

    def record_score(self, score: int, completed: bool) -> bool:
        """
        记录今日成绩

        Args:
            score: 得分
            completed: 是否完成

        Returns:
            是否刷新纪录
        """
        today = self._get_date_string()

        # 初始化今日记录
        if today not in self.daily_records:
            self.daily_records[today] = {
                'completed': False,
                'best_score': 0,
                'attempts': 0,
                'last_attempt': None
            }

        record = self.daily_records[today]
        record['attempts'] += 1
        record['last_attempt'] = datetime.now().isoformat()

        # 检查是否刷新纪录
        is_new_record = score > record.get('best_score', 0)
        if is_new_record:
            record['best_score'] = score

        if completed and not record['completed']:
            record['completed'] = True

        self._save_records()
        return is_new_record

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """
        获取每日挑战排行榜

        Args:
            limit: 显示条目数

        Returns:
            排行榜列表
        """
        records = []
        for date_str, data in sorted(self.daily_records.items(), reverse=True):
            if data.get('best_score', 0) > 0:
                records.append({
                    'date': date_str,
                    'best_score': data['best_score'],
                    'completed': data.get('completed', False),
                    'attempts': data.get('attempts', 0)
                })

        return records[:limit]

    def get_streak(self) -> int:
        """
        获取连续完成天数

        Returns:
            连续完成天数
        """
        streak = 0
        current_date = datetime.now()

        while True:
            date_str = self._get_date_string(current_date)
            record = self.daily_records.get(date_str, {})

            if record.get('completed', False):
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break

        return streak

    def _load_records(self):
        """从文件加载记录"""
        if self.save_path.exists():
            try:
                with open(self.save_path, 'r', encoding='utf-8') as f:
                    self.daily_records = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.daily_records = {}

    def _save_records(self):
        """保存记录到文件"""
        try:
            self.save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.save_path, 'w', encoding='utf-8') as f:
                json.dump(self.daily_records, f, ensure_ascii=False, indent=2)
        except IOError:
            pass


class DailyChallengeView:
    """每日挑战界面"""

    def __init__(self, challenge: DailyChallenge):
        self.challenge = challenge

    def show_daily_info(self):
        """显示今日挑战信息"""
        daily = self.challenge.get_daily_challenge()

        print("\n" + "=" * 50)
        print(f"📅 每日挑战 - {daily['date']}")
        print("=" * 50)

        if daily['completed']:
            print(f"✅ 已完成！最佳成绩：{daily['best_score']}")
        else:
            print("⏳ 今日挑战尚未完成")

        levels = daily.get('levels', [])
        if levels:
            print(f"📋 挑战关卡：{', '.join(map(str, levels))}")

        streak = self.challenge.get_streak()
        if streak > 0:
            print(f"🔥 连续完成：{streak} 天")

        print()

    def show_leaderboard(self, limit: int = 10):
        """显示每日挑战排行榜"""
        leaderboard = self.challenge.get_leaderboard(limit)

        print("\n" + "=" * 50)
        print("🏆 每日挑战排行榜")
        print("=" * 50)

        if not leaderboard:
            print("暂无记录")
            return

        for i, entry in enumerate(leaderboard, 1):
            completed_mark = "✅" if entry['completed'] else "❌"
            score = entry.get('best_score', 0)
            date = entry.get('date', '?')

            print(f"{i:2}. {date} {completed_mark} 得分：{score:4}")

        print()

    def show_daily_start_prompt(self) -> bool:
        """
        显示开始每日挑战提示

        Returns:
            用户是否选择开始
        """
        daily = self.challenge.get_daily_challenge()

        print("\n" + "=" * 50)
        print("🎮 每日挑战")
        print(f"📅 {daily['date']}")
        print(f"📋 关卡：{', '.join(map(str, daily.get('levels', [])))}")

        if daily.get('best_score', 0) > 0:
            print(f"📊 历史最佳：{daily['best_score']}")

        streak = self.challenge.get_streak()
        if streak > 0:
            print(f"🔥 当前连续：{streak} 天")

        print("=" * 50)

        # 直接返回True，让调用者处理游戏逻辑
        return True


def create_daily_challenge(levels: List) -> DailyChallenge:
    """创建每日挑战管理器"""
    return DailyChallenge(levels)


if __name__ == "__main__":
    # 测试每日挑战系统
    from game.level import Level

    # 模拟关卡数据
    test_levels = [
        Level(level_number=i, title=f"测试关卡{i}", diagnosis="测试",
              selected_drugs=[], available_drugs=["药物A", "药物B"],
              correct_add=["药物A"], correct_conflict=["药物B"],
              score=10, difficulty="normal", explanation="测试",
              hint="测试提示", patient={})
        for i in range(1, 6)
    ]

    challenge = create_daily_challenge(test_levels)

    # 测试获取每日关卡
    daily = challenge.get_daily_challenge()
    print("今日挑战：")
    print(f"  日期：{daily['date']}")
    print(f"  关卡：{daily['levels']}")

    # 测试排行榜
    challenge.record_score(85, False)
    challenge.record_score(100, True)
    challenge.show_leaderboard()

    # 测试连续天数
    print(f"连续完成：{challenge.get_streak()} 天")