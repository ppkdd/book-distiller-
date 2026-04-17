#!/usr/bin/env python3
"""
Skill 检索系统 - 根据用户问题匹配最合适的 Skill
"""

import json
import os
import re
from pathlib import Path
from typing import List, Dict, Optional

SKILLS_DIR = Path(__file__).parent / "skills"


def load_all_skills() -> List[Dict]:
    """加载所有 Skills"""
    skills = []
    for book_dir in SKILLS_DIR.iterdir():
        if book_dir.is_dir():
            for skill_file in book_dir.glob("*.json"):
                with open(skill_file, "r", encoding="utf-8") as f:
                    skill = json.load(f)
                    skill["_book"] = book_dir.name
                    skills.append(skill)
    return skills


def calculate_match_score(query: str, skill: Dict) -> float:
    """
    计算用户问题与 Skill 的匹配度
    关键词必须先出现在query中，才累加其他匹配分
    支持中文单字/双字灵活匹配
    """
    score = 0.0
    query_lower = query.lower()

    # 收集所有可匹配的文本
    keywords = skill.get("keywords", [])

    # 找出哪些关键词出现在了query中
    matched_kw_in_query = set()
    for kw in keywords:
        kw_lower = kw.lower()
        if len(kw) >= 2:
            # 完整匹配
            if kw_lower in query_lower:
                score += 5.0
                matched_kw_in_query.add(kw)
            # 中文双字以上关键词：检查每个2字组合是否匹配
            elif any(kw_lower[i:i+2] in query_lower for i in range(len(kw_lower)-1)):
                score += 3.0  # 部分匹配给稍低分数
                matched_kw_in_query.add(kw)

    # 只有出现在query中的关键词，才在conditions/context/methodology/name中累加分
    for kw in matched_kw_in_query:
        # 2. conditions 中有这个kw
        for cond in skill.get("trigger", {}).get("conditions", []):
            if kw in cond.lower():
                score += 2.0
                break

        # 3. context 中有这个kw
        for ctx in skill.get("trigger", {}).get("context", []):
            if kw in ctx.lower():
                score += 1.5
                break

        # 4. methodology 中有这个kw
        if kw in skill.get("methodology", "").lower():
            score += 2.0

        # 5. name 中有这个kw
        if kw in skill.get("name", "").lower():
            score += 1.5

    return score


def search_skills(query: str, top_k: int = 3) -> List[Dict]:
    """
    根据用户问题检索最匹配的 Skills

    Args:
        query: 用户的问题
        top_k: 返回前 k 个最匹配的 Skill

    Returns:
        匹配的 Skill 列表，按匹配度排序
    """
    all_skills = load_all_skills()

    # 计算每个 Skill 的匹配度
    scored_skills = []
    for skill in all_skills:
        score = calculate_match_score(query, skill)
        if score > 0:
            scored_skills.append((score, skill))

    # 按分数降序排序
    scored_skills.sort(key=lambda x: x[0], reverse=True)

    # 返回 top_k
    return [skill for score, skill in scored_skills[:top_k]]


def format_skill_for_agent(skill: Dict) -> str:
    """
    将 Skill 格式化为 Agent 可读的文本
    """
    lines = [
        f"## Skill: {skill['name']}",
        f"",
        f"**触发条件**：",
    ]

    for cond in skill.get("trigger", {}).get("conditions", []):
        lines.append(f"- {cond}")

    lines.append(f"")
    lines.append(f"**边界限制**：")
    lines.append(f"- 适用：{', '.join(skill.get('boundaries', {}).get('included', []))}")
    lines.append(f"- 不适用：{', '.join(skill.get('boundaries', {}).get('excluded', []))}")

    lines.append(f"")
    lines.append(f"**执行步骤**：")
    for i, step in enumerate(skill.get("execution_steps", []), 1):
        lines.append(f"{i}. {step}")

    lines.append(f"")
    lines.append(f"**质量验证**：")
    for v in skill.get("quality_verification", []):
        lines.append(f"- {v}")

    lines.append(f"")
    lines.append(f"**来源**：{skill.get('source', {}).get('book', '')} - {skill.get('source', {}).get('author', '')}")

    return "\n".join(lines)


def get_skill_by_name(name: str) -> Optional[Dict]:
    """根据名称获取 Skill"""
    all_skills = load_all_skills()
    for skill in all_skills:
        if skill["name"] == name:
            return skill
    return None


def list_books() -> List[str]:
    """列出所有已导入的书籍"""
    books = []
    for book_dir in SKILLS_DIR.iterdir():
        if book_dir.is_dir():
            books.append(book_dir.name)
    return books


def list_skills_by_book(book_name: str) -> List[Dict]:
    """列出某本书的所有 Skills"""
    book_dir = SKILLS_DIR / book_name
    if not book_dir.exists():
        return []

    skills = []
    for skill_file in book_dir.glob("*.json"):
        with open(skill_file, "r", encoding="utf-8") as f:
            skills.append(json.load(f))
    return skills


if __name__ == "__main__":
    # 测试检索
    print("=" * 60)
    print("已导入的书籍：", list_books())
    print("=" * 60)

    test_queries = [
        "如何让朋友帮我搬家？",
        "4S店销售有什么技巧？",
        "超市插队怎么说？",
    ]

    for q in test_queries:
        print(f"\n查询：{q}")
        print("-" * 40)
        results = search_skills(q, top_k=2)
        for i, skill in enumerate(results, 1):
            print(f"{i}. {skill['name']} (匹配度: {calculate_match_score(q, skill):.1f})")
