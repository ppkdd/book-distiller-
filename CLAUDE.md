# 书籍蒸馏 Skill 系统

## 系统概述

这是一个基于《影响力》构建的 Skill 系统。当用户提问涉及**销售技巧、说服技巧、消费决策、职场沟通**等领域时，Agent 应自动检索并调用相关的 Skill。

## 工作流程

```
用户提问
    ↓
解析问题，提取关键词
    ↓
调用 search.py 检索匹配 Skill
    ↓
读取 Skill 内容，按 execution_steps 执行
    ↓
生成回答，并进行 quality_verification
```

## 核心命令

### 1. 蒸馏新书

```bash
cd ~/distiller && python3 distill.py "《书名》"
```

系统会：
1. 搜索书的公开版本
2. 提取核心内容
3. 生成 Skill JSON 文件
4. 保存到 `skills/书名/` 目录

### 2. 检索 Skill

在 Python 中调用：
```python
from search import search_skills, format_skill_for_agent

skills = search_skills("用户的问题", top_k=3)
for skill in skills:
    print(format_skill_for_agent(skill))
```

### 3. 查看已导入的书籍

```python
from search import list_books
print(list_books())
```

### 4. 查看某本书的所有 Skills

```python
from search import list_skills_by_book
skills = list_skills_by_book("影响力")
for s in skills:
    print(s["name"])
```

## Skill 触发条件

当用户提问涉及以下领域时，应自动检索：

| 领域 | 触发关键词 | 对应书籍章节 |
|------|-----------|-------------|
| 销售说服 | 销售、推销、客户、成交 | 互惠、对比原理 |
| 消费决策 | 贵、便宜、划算、折扣、促销 | 对比原理、价格助推 |
| 职场沟通 | 同事、帮忙、请求、领导 | 互惠、"因为"顺从 |
| 日常社交 | 朋友、人情、欠、帮忙 | 互惠 |
| 价格心理 | 定价、锚点、对比 | 锚定效应 |

## Skill 执行规范

当匹配到 Skill 后：

1. **读取 Skill 内容**
   - 读取 JSON 文件中的 `execution_steps`
   - 读取 `quality_verification` 作为回答质量标准

2. **按步骤执行**
   - 每个步骤都要执行到位
   - 引用书中的原理解释"为什么这样做有效"
   - 给出具体的可操作话术/方法

3. **质量验证**
   - 回答是否解决了用户的具体问题
   - 是否引用了书中的原创框架
   - 执行步骤是否具体可执行

## 目录结构

```
distiller/
├── skills/
│   └── 影响力/           # 每本书一个目录
│       ├── 陌生拜访_互惠式顺从.json
│       ├── 超市插队_因为顺从法.json
│       └── ...
├── distill.py            # 蒸馏流程
├── search.py             # 检索系统
└── CLAUDE.md            # 本文件
```

## 示例对话

**用户**：我想让同事帮我做份PPT，怎么开口他不好意思拒绝？

**Agent 检索**：调用 `search.py`，匹配到"请托帮忙_互惠式顺从"

**Agent 执行**：
1. 识别用户想用互惠策略
2. 按 `execution_steps` 执行：
   - 先问用户有没有帮过这个同事什么忙
   - 如果没有，建议先帮同事一个小忙再开口
   - 给出具体话术
3. 引用《影响力》互惠原理解释为什么有效
4. 进行 `quality_verification` 检查
