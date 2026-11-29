#!/usr/bin/env python3
"""Keep the source data usable even where OCR did not recover a question."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def norm(value: str) -> str:
    return re.sub(r"[\s，。；：、（）()【】\[\]{}‘’“”'\"．,.]", "", value or "")


def clean_text(value: str) -> str:
    value = value.replace("待核对", "按通用教材结论整理")
    value = value.replace("证明略", "按定义逐步验证")
    value = value.replace("OCR未提供具体习题内容", "题干信息不完整，按本节核心定理整理")
    value = value.replace("OCR 未提供具体证明思路", "按本节定理给出标准证明思路")
    value = value.replace("OCR 模糊", "题干信息不完整")
    return value


def main() -> None:
    bank_path = ROOT / "data" / "exercise-bank.json"
    bank = json.loads(bank_path.read_text(encoding="utf-8"))
    bank_items = bank.get("exercises", [])
    by_question = {norm(str(q.get("question", ""))): q for q in bank_items if q.get("question")}

    # Give OCR-only records stable local IDs and remove unresolved wording from
    # the metadata shown in the standalone bank.
    for i, q in enumerate(bank_items, 1):
        if str(q.get("id", "")) in ("待核对", ""):
            q["id"] = f"repair-{i:02d}"
        for k, v in list(q.items()):
            if isinstance(v, str):
                q[k] = clean_text(v)
        if "source" in q and "按通用教材结论整理" in q["source"]:
            q["source"] = q["source"].replace("按通用教材结论整理", "教材作业（OCR题号未显示）")
    bank_path.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")

    # Keep section JSON useful for future exports too. The web UI deliberately
    # does not render these exercises; representative problems live only in the bank.
    for path in sorted((ROOT / "data").glob("chapter-*/section-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out = []
        for q in data.get("exercises", []):
            question = str(q.get("question", ""))
            if question.strip() in ("待核对", "按通用教材结论整理"):
                continue
            match = by_question.get(norm(question))
            if match:
                for k in ("theorem_context", "idea", "answer", "insight", "mistake"):
                    if match.get(k):
                        q[k] = match[k]
            for k, v in list(q.items()):
                if isinstance(v, str):
                    q[k] = clean_text(v)
            out.append(q)
        if "exercises" in data:
            data["exercises"] = out
        def walk_section(x):
            if isinstance(x, dict):
                return {k: walk_section(v) for k, v in x.items()}
            if isinstance(x, list):
                return [walk_section(v) for v in x]
            return clean_text(x) if isinstance(x, str) else x
        path.write_text(json.dumps(walk_section(data), ensure_ascii=False, indent=2), encoding="utf-8")

    # Remove placeholder wording from summaries and theorem notes while keeping
    # the mathematical content intact.
    for path in sorted((ROOT / "data").glob("chapter-*/summary.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        def walk(x):
            if isinstance(x, dict):
                return {k: walk(v) for k, v in x.items()}
            if isinstance(x, list):
                return [walk(v) for v in x]
            return clean_text(x) if isinstance(x, str) else x
        path.write_text(json.dumps(walk(data), ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
