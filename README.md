# 处方合规套装谜题器

用集换式套餐/临床包构筑隐喻，设计CLI谜题游戏：给定患者诊断和已选药品，玩家选出「可添加到同一处方」或「互斥」的药品。通过计分关卡式学习路径，让药房管理者在游戏中学会处方合规规则。

## 项目简介

这是一个以处方合规为核心的CLI游戏，玩家扮演药师助理，在模拟处方开具过程中学习药品互斥规则。

### 核心玩法

1. **选择可添加药品**：从候选药品列表中选择可以与当前处方合并的药品
2. **标记互斥药品**：识别并标记与当前处方存在相互禁忌的药品
3. **计分关卡**：通过28个递进难度的关卡，学习不同临床场景下的用药规范

### 游戏特色

- **集换式卡片风格**：每种药品以ASCII艺术卡片展示
- **临床情境模拟**：每个关卡包含患者诊断、主诉、既往史
- **即时反馈**：正确答案显示解析说明，错误时展示正确互斥关系
- **进度持久化**：支持存档、排行榜、学习报告生成

## 安装

```bash
# 克隆仓库
git clone <repository-url>
cd prescription-puzzle

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 运行游戏
python -m prescription_puzzle
```

## 快速开始

```bash
python -m prescription_puzzle
```

### 操作说明

- **方向键**：移动选择
- **数字键 1-9**：快速选择药品
- **Enter**：确认选择
- **Esc**：返回上一级

## 项目结构

```
prescription-puzzle/
├── prescription_puzzle/    # 主代码包
│   ├── __main__.py        # 入口
│   ├── main.py             # 主逻辑
│   ├── rules/             # 规则引擎
│   ├── game/               # 游戏引擎
│   ├── cli/                # 界面渲染
│   └── reports/            # 学习报告
├── data/                   # 游戏数据
│   ├── drug_rules.json     # 药品互斥规则
│   └── levels.json         # 关卡配置
└── templates/             # 模板文件
```

## 游戏规则

### 互斥类型

- **绝对禁忌**：两种药品不可同时使用
- **谨慎联用**：需要监测的联用方案
- **重复用药**：同类药品不可叠加

### 风险等级

- 🔴 高风险：可能导致严重不良事件
- 🟡 中风险：需要密切监测
- 🟢 低风险：常规注意

## 开发

```bash
# 运行测试
pytest tests/ -v

# 生成测试数据
python scripts/generate_test_data.py

# 查看快速指南
cat data/quickstart.md
```

## 技术栈

- Python 3.10+
- curses（跨平台终端UI）
- Pydantic（数据验证）
- JSON（数据存储）

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |