#!/usr/bin/env python3
"""书籍蒸馏测试脚本 - 调用 MiniMax API"""

import requests
import json
import os

# 配置
API_KEY = "sk-cp-8tYtm8Gh26sEfIYYDfZfVkYf0IGvwA1uELnZxRvtjjlK3suDq4Xg2wyNHwiINHBDA9eGlZ03rTrd54lidfNR69vwrwqli_REqxM4bOtLLUufNj8Bf6xZ_Ww"
BASE_URL = "https://api.minimax.chat/v1"
MODEL = "MiniMax-M2.7"

# 读取书的内容（取前5000字作为测试）
BOOK_PATH = "/Users/tianqingshi/Downloads/影响力（珍藏版）.pdf"

def call_minimax(prompt, system_prompt="你是一个专业的书籍分析专家和知识蒸馏专家。"):
    """调用 MiniMax API"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 4000
    }

    response = requests.post(
        f"{BASE_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=120
    )

    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

    return response.json()["choices"][0]["message"]["content"]


def stage1_book_overview(book_content):
    """阶段1：整书理解"""
    prompt = f"""你是一个书籍分析专家。请先全面理解以下书籍内容，然后输出：

## Book Overview
- 主题分类：（精确到子领域）
- 一句话主旨：（用一句话说清楚这本书的核心价值）
- 逻辑链条：（描述章与章之间的论证/叙述关系，帮助理解作者思路）
- 目标读者：（这本书适合什么样的读者，能解决什么具体问题）

注意：逻辑链条要具体描述"为什么某章要放在这里"，而非只是章节目录。

以下是书籍内容：
{book_content[:8000]}
"""
    return call_minimax(prompt)


def stage2_content_extraction(book_content):
    """阶段2：内容提取"""
    prompt = f"""在理解整书的基础上，扫描并提取以下四类内容：

## Core Concepts（核心概念）
识别书中原创的术语、模型、框架或理论。
输出格式：
- 名称：（如"互惠原则"）
- 定义：（清晰描述）
- 适用边界：（什么时候适用，什么时候不适用）
- 在书中的位置：（章节）

## Methodologies（方法论）
识别书中提出的可复制操作步骤或系统方法。
输出格式：
- 名称：（如"拒绝-后撤术"）
- 核心步骤：（列出主要步骤）
- 适用场景：（什么时候可以用）
- 在书中的位置：（章节）

## Verified Cases（验证案例）
识别书中有数据、实验或完整故事支撑的案例。
输出格式：
- 场景描述：（什么情况）
- 具体做法：（做了什么）
- 实际结果：（产生了什么效果）
- 可信度评估：（高/中/低）

## Key Quotes（关键引用）
识别被反复论证或具有高度概括性的核心观点。
输出格式：
- 原文：（原话）
- 核心论点：（作者想表达什么）
- 佐证章节：（哪里还有类似观点）

要求：只提取真正有价值的内容，宁缺毋滥。

以下是书籍内容：
{book_content[:10000]}
"""
    return call_minimax(prompt)


def stage3_scenario_split(methodologies_text):
    """阶段3：场景拆分"""
    prompt = f"""基于以下提取出的 Methodologies，将每个方法论拆分为 2-3 个具体触发场景。

输出格式：
## Methodology: [方法论名称]
- 场景1: [具体场景描述]
- 场景2: [具体场景描述]
- 场景3: [具体场景描述]

要求：
- 每个场景要具体到"用户在什么情况下会想到用这个方法论"
- 场景之间要有差异化，避免重复
- 如果方法论本身较窄，拆2个场景即可

以下是 Methodologies 内容：
{methodologies_text}
"""
    return call_minimax(prompt)


def stage4_skill_assembly(scenarios_text, book_info):
    """阶段4：Skill 组装"""
    prompt = f"""为以下每个场景组装完整的 Skill JSON。

Skill Template：
{{
  "name": "[场景]_[核心方法论简称]",
  "trigger": {{
    "conditions": [
      "用户问：[具体问题类型]",
      "用户提到：[相关关键词]"
    ],
    "context": [
      "当前在讨论：[相关领域话题]"
    ]
  }},
  "boundaries": {{
    "included": ["本 Skill 涵盖的具体场景"],
    "excluded": ["超出本 Skill 范围的场景"]
  }},
  "execution_steps": [
    "步骤1：[具体操作，引用书中方法论]",
    "步骤2：[...]",
    "步骤3：..."
  ],
  "quality_verification": [
    "验证1：[检查回答是否解决用户具体问题]",
    "验证2：[检查是否引用了书中的原创框架而非泛泛而谈]",
    "验证3：[检查步骤是否具体可执行]"
  ],
  "source": {{
    "book": "[书名]",
    "author": "[作者]",
    "relevant_chapters": ["相关章节"],
    "key_paragraphs": ["关键段落位置"]
  }}
}}

要求：
- name 要让人一看就懂这个 Skill 是解决什么问题的
- trigger.conditions 要具体，模拟真实用户的问法
- execution_steps 要引用书中的具体方法论，不要泛泛而谈
- quality_verification 要能真正检验回答质量
- 输出完整的 JSON 格式

以下是场景和书籍信息：
{scenarios_text}

书籍基本信息：{book_info}
"""
    return call_minimax(prompt, system_prompt="你是一个专业的知识蒸馏专家，擅长将书籍内容转化为可执行的 Skill。输出必须是有效的 JSON 格式。")


if __name__ == "__main__":
    print("=" * 50)
    print("阶段1：整书理解")
    print("=" * 50)
    overview = stage1_book_overview("")
    print(overview)
    print("\n" + "=" * 50)
    print("阶段2：内容提取")
    print("=" * 50)
    content = stage2_content_extraction("")
    print(content)
