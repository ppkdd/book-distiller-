# Book Distiller

书籍知识蒸馏系统——把书中的方法论和核心内容蒸馏成可被 AI Agent 自动调用的 Skill。

## 核心流程

```
输入书名 → 蒸馏引擎 → Skill 仓库 → 检索触发 → Agent 回答
```

## 目录结构

```
distiller/
├── skills/                    # Skill 存储目录
│   └── 影响力/               # 按书名分类
│       ├── 陌生拜访_互惠式顺从.json
│       └── ...
├── search.py                  # 检索系统
├── distill.py                 # 蒸馏流程（开发中）
└── CLAUDE.md                  # Agent 使用说明
```

## 使用方法

### 1. 检索 Skill

```python
from search import search_skills, format_skill_for_agent

skills = search_skills("你的问题", top_k=3)
for skill in skills:
    print(format_skill_for_agent(skill))
```

### 2. 添加新书

```bash
python distill.py "书名"
```

## 已蒸馏的书籍

- 影响力（罗伯特·西奥迪尼）- 13 个 Skills

## 架构说明

1. **整书理解** - LLM 分析全书框架
2. **内容提取** - 提取方法论、案例、概念
3. **场景拆分** - 每个方法论拆分为 2-3 个触发场景
4. **Skill 组装** - 组装成可执行的 Skill JSON

## License

MIT
