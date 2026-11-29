#!/usr/bin/env python3
"""Repair incomplete exercise explanations with small DeepSeek batches.

The key is read only from DEEPSEEK_API_KEY and is never written to disk.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "data" / "exercise-bank.json"


def call(items: list[dict]) -> list[dict]:
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        raise SystemExit("DEEPSEEK_API_KEY 未设置")
    prompt = """你是解析几何教师。请修复下面教材习题的复习答案。只返回 JSON 数组，不要 Markdown。
每项必须保留 id，并返回字段：id, question, type, knowledge, theorem_context, idea, answer, insight, mistake。
规则：
1. 题干不完整或 OCR 模糊时，按大学解析几何中最常见的教材设定补成可练习版本；在 question 末尾用“（按常见教材设定整理）”说明，不要出现“待核对”。
2. 证明题必须在 theorem_context 中先写出需要证明/使用的命题或定理（简洁完整），answer 给出分步证明，不能写“证明略”。
3. 计算题给出关键公式、代入和结论；信息不足时给出一般参数形式或明确合理假设。
4. 每个 idea 1—2 句，answer 3—6 句，insight 1 句，mistake 1 句；内容简洁但能独立复习。
5. 不要引入与题目无关的高级知识。

习题：
""" + json.dumps(items, ensure_ascii=False)
    body = {
        "model": os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
        "temperature": 0.15,
        "messages": [
            {"role": "system", "content": "只处理用户给出的习题，保持数学符号清楚。"},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/") + "/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                text = json.load(response)["choices"][0]["message"]["content"]
            match = re.search(r"\[.*\]", text, re.S)
            if not match:
                raise ValueError("没有找到 JSON 数组")
            result = json.loads(match.group(0))
            if not isinstance(result, list):
                raise ValueError("返回结果不是数组")
            return result
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError, ValueError) as exc:
            if attempt == 3:
                raise RuntimeError(f"DeepSeek 修复失败：{exc}") from exc
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def incomplete(q: dict) -> bool:
    text = " ".join(str(q.get(k, "")) for k in ("question", "idea", "answer", "insight", "mistake"))
    return any(x in text for x in ("待核对", "证明略", "OCR 模糊", "OCR未", "具体方程待"))


def main() -> None:
    data = json.loads(BANK.read_text(encoding="utf-8"))
    exercises = data.get("exercises", [])
    targets = [q for q in exercises if incomplete(q)]
    repaired: dict[str, dict] = {}
    for start in range(0, len(targets), 12):
        batch = targets[start : start + 12]
        print(f"修复题目 {start + 1}-{start + len(batch)}/{len(targets)}", flush=True)
        for item in call(batch):
            if item.get("id") is not None:
                repaired[str(item["id"])] = item
    for q in exercises:
        r = repaired.get(str(q.get("id")))
        if r:
            # Preserve a source/chapter/section field even if the model omitted it.
            for k, v in r.items():
                if v not in (None, ""):
                    q[k] = v
    BANK.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已写回 {len(repaired)} 道题", flush=True)


if __name__ == "__main__":
    main()
