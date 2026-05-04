"""
成就系统
首次通关、新手、熟练、专家等成就徽章，解锁条件判定
"""
import json
from pathlib import Path
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Achievement:
    """成就定义"""
    id: str
    name: str
    description: str
    icon: str
    condition: str  # 条件描述
    unlocked: bool = False
    unlocked_at: Optional[str] = None
    progress: int = 0
    target: int = 1

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'condition': self.condition,
            'unlocked': self.unlocked,
            'unlocked_at': self.unlocked_at,
            'progress': self.progress,
            'target': self.target
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Achievement':
        return cls(**data)


@dataclass
class AchievementManager:
    """成就管理器"""
    achievements: List[Achievement] = field(default_factory=list)
    save_path: Optional[Path] = None

    def __post_init__(self):
        if self.save_path is None:
            project_root = Path(__file__).parent.parent
            self.save_path = project_root / "data" / "achievements.json"
        self._load()

    def _load(self):
        """加载成就数据"""
        if self.save_path.exists():
            try:
                with open(self.save_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.achievements = [Achievement.from_dict(a) for a in data]
            except (json.JSONDecodeError, IOError):
                self.achievements = self._get_default_achievements()
        else:
            self.achievements = self._get_default_achievements()

    def _save(self):
        """保存成就数据"""
        try:
            self.save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.save_path, 'w', encoding='utf-8') as f:
                json.dump([a.to_dict() for a in self.achievements], f,
                         ensure_ascii=False, indent=2)
        except IOError:
            pass

    def _get_default_achievements(self) -> List[Achievement]:
        """获取默认成就列表"""
        return [
            # 新手成就
            Achievement(
                id="first_correct",
                name="初出茅庐",
                description="回答正确第一道题",
                icon="🌱",
                condition="回答正确1次",
                target=1
            ),
            Achievement(
                id="first_level_pass",
                name="首关突破",
                description="通过第一个关卡",
                icon="🚪",
                condition="通过第1关",
                target=1
            ),
            Achievement(
                id="first_game",
                name="初试锋芒",
                description="完成第一局游戏",
                icon="🎮",
                condition="完成1局游戏",
                target=1
            ),

            # 进阶成就
            Achievement(
                id="five_correct",
                name="五连正确",
                description="连续答对5道题",
                icon="🌟",
                condition="连续答对5次",
                target=5
            ),
            Achievement(
                id="ten_correct",
                name="十全十美",
                description="连续答对10道题",
                icon="✨",
                condition="连续答对10次",
                target=10
            ),
            Achievement(
                id="levels_5_pass",
                name="小试牛刀",
                description="通过前5个关卡",
                icon="📖",
                condition="通过5关",
                target=5
            ),
            Achievement(
                id="levels_10_pass",
                name="渐入佳境",
                description="通过前10个关卡",
                icon="📚",
                condition="通过10关",
                target=10
            ),

            # 专家成就
            Achievement(
                id="levels_20_pass",
                name="学有小成",
                description="通过前20个关卡",
                icon="🎓",
                condition="通过20关",
                target=20
            ),
            Achievement(
                id="perfect_round",
                name="完美通关",
                description="一命通关",
                icon="💎",
                condition="零失误通关",
                target=1
            ),
            Achievement(
                id="score_500",
                name="五百强",
                description="单局得分超过500",
                icon="🏅",
                condition="得分超过500",
                target=500
            ),
            Achievement(
                id="score_1000",
                name="千分王",
                description="单局得分超过1000",
                icon="🏆",
                condition="得分超过1000",
                target=1000
            ),

            # 特殊成就
            Achievement(
                id="all_levels_pass",
                name="全能药师",
                description="通关所有关卡",
                icon="👑",
                condition="通关全部关卡",
                target=28
            ),
            Achievement(
                id="daily_streak_3",
                name="三日之约",
                description="连续3天完成每日挑战",
                icon="🔥",
                condition="连续完成3天",
                target=3
            ),
            Achievement(
                id="daily_streak_7",
                name="一周坚持",
                description="连续7天完成每日挑战",
                icon="💪",
                condition="连续完成7天",
                target=7
            ),
            Achievement(
                id="daily_streak_30",
                name="月度达人",
                description="连续30天完成每日挑战",
                icon="🌙",
                condition="连续完成30天",
                target=30
            ),
            Achievement(
                id="rules_master",
                name="规则大师",
                description="查看所有规则说明",
                icon="📜",
                condition="查看全部规则",
                target=50
            ),
        ]

    def get_achievement(self, achievement_id: str) -> Optional[Achievement]:
        """获取指定成就"""
        for a in self.achievements:
            if a.id == achievement_id:
                return a
        return None

    def unlock(self, achievement_id: str) -> bool:
        """
        解锁成就

        Returns:
            是否成功解锁（新解锁返回True，已经解锁返回False）
        """
        achievement = self.get_achievement(achievement_id)
        if not achievement or achievement.unlocked:
            return False

        achievement.unlocked = True
        achievement.unlocked_at = datetime.now().isoformat()
        achievement.progress = achievement.target
        self._save()
        return True

    def update_progress(self, achievement_id: str, progress: int) -> bool:
        """
        更新成就进度

        Returns:
            是否达到目标并解锁
        """
        achievement = self.get_achievement(achievement_id)
        if not achievement:
            return False

        achievement.progress = progress
        if progress >= achievement.target and not achievement.unlocked:
            achievement.unlocked = True
            achievement.unlocked_at = datetime.now().isoformat()
            self._save()
            return True

        self._save()
        return False

    def check_and_unlock(self, achievement_id: str) -> bool:
        """检查条件并解锁成就"""
        achievement = self.get_achievement(achievement_id)
        if not achievement or achievement.unlocked:
            return False

        achievement.progress = achievement.target
        achievement.unlocked = True
        achievement.unlocked_at = datetime.now().isoformat()
        self._save()
        return True

    def get_unlocked(self) -> List[Achievement]:
        """获取已解锁成就"""
        return [a for a in self.achievements if a.unlocked]

    def get_locked(self) -> List[Achievement]:
        """获取未解锁成就"""
        return [a for a in self.achievements if not a.unlocked]

    def get_all(self) -> List[Achievement]:
        """获取所有成就"""
        return self.achievements

    def get_recently_unlocked(self, limit: int = 5) -> List[Achievement]:
        """获取最近解锁的成就"""
        unlocked = self.get_unlocked()
        sorted_achievements = sorted(
            unlocked,
            key=lambda a: a.unlocked_at or "",
            reverse=True
        )
        return sorted_achievements[:limit]


class AchievementView:
    """成就展示界面"""

    def __init__(self, manager: AchievementManager):
        self.manager = manager

    def show_achievements(self, show_locked: bool = True):
        """显示成就列表"""
        print("\n" + "=" * 50)
        print("🏅 成就系统")
        print("=" * 50)

        unlocked = self.manager.get_unlocked()
        locked = self.manager.get_locked()

        # 统计信息
        total = len(self.manager.get_all())
        unlocked_count = len(unlocked)
        print(f"\n解锁进度：{unlocked_count}/{total} ({unlocked_count*100//total}%)")

        # 已解锁成就
        if unlocked:
            print("\n✅ 已解锁：")
            for a in sorted(unlocked, key=lambda x: x.unlocked_at or "", reverse=True):
                print(f"  {a.icon} {a.name} - {a.description}")

        # 未解锁成就
        if show_locked and locked:
            print("\n🔒 未解锁：")
            for a in locked:
                progress = a.progress / a.target * 100 if a.target > 0 else 0
                print(f"  {a.icon} {a.name} - {a.description} [{a.progress}/{a.target}]")

        print()

    def show_recent_unlocks(self, limit: int = 3):
        """显示最近解锁的成就"""
        recent = self.manager.get_recently_unlocked(limit)

        print("\n" + "=" * 50)
        print("🆕 最近解锁")
        print("=" * 50)

        if not recent:
            print("暂无")
            return

        for a in recent:
            print(f"  {a.icon} {a.name} - {a.description}")
            if a.unlocked_at:
                # 显示相对时间
                print(f"      {a.unlocked_at}")

        print()

    def show_unlock_notification(self, achievement: Achievement):
        """显示解锁通知"""
        print("\n" + "═" * 40)
        print(f"🎉 成就解锁！")
        print("═" * 40)
        print(f"  {achievement.icon} {achievement.name}")
        print(f"  {achievement.description}")
        print("═" * 40 + "\n")


# 全局成就管理器实例
_achievement_manager: Optional[AchievementManager] = None


def get_achievement_manager() -> AchievementManager:
    """获取全局成就管理器"""
    global _achievement_manager
    if _achievement_manager is None:
        _achievement_manager = AchievementManager()
    return _achievement_manager


def check_achievement(achievement_id: str) -> bool:
    """检查并解锁成就"""
    return get_achievement_manager().check_and_unlock(achievement_id)


def update_achievement_progress(achievement_id: str, progress: int) -> bool:
    """更新成就进度"""
    return get_achievement_manager().update_progress(achievement_id, progress)


if __name__ == "__main__":
    # 测试成就系统
    manager = AchievementManager()

    # 模拟解锁成就
    print("测试成就系统：")
    print("\n1. 检查成就状态")
    all_ach = manager.get_all()
    print(f"总成就数：{len(all_ach)}")

    print("\n2. 模拟解锁第一个成就")
    success = manager.unlock("first_correct")
    print(f"解锁结果：{success}")

    print("\n3. 更新进度")
    success = manager.update_progress("five_correct", 3)
    print(f"更新进度3/5：{success}")

    print("\n4. 显示成就")
    view = AchievementView(manager)
    view.show_achievements()

    print("\n5. 显示最近解锁")
    view.show_recent_unlocks()