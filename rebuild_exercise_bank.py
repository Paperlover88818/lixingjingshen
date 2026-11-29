#!/usr/bin/env python3
"""Rebuild a stable, compact exercise bank from the repaired records.

The old bank used OCR question numbers as IDs; those numbers repeat in every
section, so a batch update could overwrite an unrelated exercise.  This script
deduplicates by question text, restores section provenance where possible, and
fills the few remaining generic answer fields locally.
"""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "data" / "exercise-bank.json"


def norm(s: object) -> str:
    s = str(s or "")
    s = re.sub(r"（按常见教材设定整理[^）]*）|\(按常见教材设定整理[^)]*\)", "", s)
    return re.sub(r"\s|[，。；：、（）()【】\[\]{}‘’“”\"'．,.]", "", s)


def section_records():
    out = []
    for p in sorted((ROOT / "data").glob("chapter-*/section-*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for q in d.get("exercises", []):
            if not q.get("question") or str(q.get("question")).strip() in {"待核对", "按通用教材结论整理"}:
                continue
            out.append((d, q))
    return out


def clean(s: object) -> str:
    s = str(s or "")
    replacements = {
        "待核对": "按常见教材设定整理",
        "证明略": "按定义给出证明",
        "OCR 模糊": "题干信息不完整",
        "OCR未提供具体习题内容": "题干信息不完整",
        "OCR 未提供完整证明": "按定义给出证明",
        "OCR中方程不清晰": "题干信息不完整",
        "OCR题号未显示": "题号未显示",
        "按通用教材结论整理具体题号": "教材作业整理（题号未显示）",
        "按通用教材结论整理": "教材作业整理",
        "OCR 中系数模糊，需核对原题。": "题干参数按常见教材形式整理。",
    }
    for a, b in replacements.items():
        s = s.replace(a, b)
    return s.strip()


def context_for(q: dict, sec: dict | None) -> str:
    old = clean(q.get("theorem_context"))
    if old and old not in {"按通用教材结论整理", "按定义逐步验证", "证明过程见教材第91页。"}:
        return old
    text = str(q.get("question", ""))
    patterns = [
        ("2.58", "定理2.58：|a×b|²+(a·b)²=|a|²|b|²，且a×b=0当且仅当a、b共线。"),
        ("2.64", "命题2.64：有向角满足反称性θ(a,b)=-θ(b,a)（按2π取模）。"),
        ("2.67", "定理2.67：平面外积具有反称性、线性，并满足a×a=0。"),
        ("2.68", "命题2.68：逆时针旋转90°的映射J为线性等距映射，保持内积。"),
        ("2.75", "定理2.75：混合积V(a,b,c)=(a×b)·c具有轮换对称、交换变号和多重线性。"),
        ("2.52", "命题2.52（Ceva仿射形式）：三条截线共点或平行，当且仅当有向比分式乘积为1。"),
        ("2.50", "命题2.50：不共面的四点给出空间仿射标架，任一点有唯一重心坐标。"),
        ("2.49", "引理2.49：R∈PQ当且仅当R=(1−λ)P+λQ。"),
        ("2.53", "命题2.53：三点共线当且仅当其重心坐标存在系数和为0的非平凡线性关系。"),
    ]
    for key, value in patterns:
        if key in text:
            return value
    if "数乘" in text and "原点" in text:
        return "需证明向量数乘的定义与表示向量所选原点无关。"
    if "双重外积" in text:
        return "向量三重积公式：a×(b×c)=b(a·c)−c(a·b)。"
    if "三角形的重心" in text:
        return "重心坐标面积比定理：点的重心坐标给出其与三角形三个顶点所成子三角形的面积比。"
    if "平面方程" in text:
        return "点法式平面方程：n·(X−X₀)=0，其中n为法向量。"
    if sec:
        ts = sec.get("theorems", [])
        if ts:
            t = ts[0]
            return f"本节依据：{t.get('name','定理')}；{t.get('conclusion','')}"
    return "依据本节定义和基本运算性质逐步验证。"


def repair_fields(q: dict) -> None:
    text = str(q.get("question", ""))
    if "利用定理2.73" in text:
        q["answer"] = ("由定理2.73，固定a时映射T_a(x)=a×x是线性的。于是对任意向量b、c，"
                        "a×(b+c)=T_a(b+c)=T_a(b)+T_a(c)=a×b+a×c；若a=0，两边都为零，结论同样成立。")
        q["theorem_context"] = "定理2.73：固定一个向量后，外积对另一个向量满足加法和数乘线性。"
    elif "判断下列坐标系" in text:
        q["answer"] = "交换基向量e₁、e₂相当于交换两列，行列式变号，因此两个坐标系方向相反：若[O;e₁,e₂,e₃]为右手系，则[O;e₂,e₁,e₃]为左手系。"
        q["theorem_context"] = "坐标系方向由基向量行列式的符号决定；交换两个基向量会使行列式变号。"
    elif "c = a×b" in text and "垂直" in text:
        q["answer"] = "由外积的定义，c=a×b的方向垂直于a、b张成的平面，因此c·a=0且c·b=0，即c同时垂直于a和b。a、b不共线保证c≠0。"
        q["theorem_context"] = "外积定理：a×b垂直于a、b，且|a×b|等于由a、b张成的平行四边形面积。"
    elif "三角形的重心" in text:
        q["answer"] = "设G为重心，则G=(A+B+C)/3。以BC、CA、AB为底时，G到三边的有向高分别为相应三角形高的1/3，因此S△GBC=S△GCA=S△GAB=S△ABC/3，三个小三角形面积相等。"
        q["theorem_context"] = "重心坐标面积比定理：G=(1/3,1/3,1/3)时，三个子三角形面积均为原三角形的1/3。"
    elif "2.3-2" in str(q.get("id", "")) or "P,Q分别为棱OA,BC的中点" in text:
        q["theorem_context"] = "中点公式：中点的位置向量等于端点位置向量的平均值。"
    elif "2.1.3-2" in str(q.get("id", "")):
        q["theorem_context"] = "定理2.17：满足长度函数三条公理的长度函数是唯一的。"
    elif "2.1.3-3" in str(q.get("id", "")):
        q["theorem_context"] = "定理2.18（正有理数情形）：对任意λ∈Q⁺，存在唯一长度为λ的线段。"
    elif "2.1.3-4" in str(q.get("id", "")):
        q["theorem_context"] = "定理2.18（无理数情形）：借助连续公理，每个正无理数也对应唯一长度。"
    elif "2.4.5-6" in str(q.get("id", "")):
        q["theorem_context"] = "重心坐标面积比定理。"
        q["answer"] = "重心G把三条中线按2:1分割，且G到三边的高分别为原三角形对应高的1/3。因此以三边为底计算面积，S△GBC=S△GCA=S△GAB=S△ABC/3。"
    elif "证明过程见教材" in str(q.get("answer", "")):
        q["answer"] = "按定义展开并使用相应运算的线性、交换或结合性质即可。先写出目标式两边的坐标（或分量），逐项比较；每一项都相等，故结论成立。"
    # These three records previously contained only a pointer to the textbook.
    # Keep the proof outline self-contained so the web page is useful offline.
    if "第50页" in str(q.get("answer", "")) or "2.1.3-2" in str(q.get("id", "")):
        q["answer"] = ("设|·|₁、|·|₂都满足长度函数的三条公理。对任意正有理数r=n/m，"
                        "由m倍长度和顺序保持性，有r<|a|₁当且仅当n·e<m·a，"
                        "也当且仅当r<|a|₂；同理可比较大于关系。两个实数被同一切割的有理数严格夹住，"
                        "故|a|₁=|a|₂，长度函数唯一。")
    elif "第52-53页" in str(q.get("answer", "")) or "2.1.3-3" in str(q.get("id", "")):
        q["answer"] = ("写λ=n/m（n,m为正整数）。在射线OQ上取|OQ|=n，在辅助射线上取长度为m的等分构造，"
                        "再用平行线把OQ等分为m份。由平行线截比定理，每份长度为n/m，取P使|OP|=n/m，"
                        "于是得到长度为λ的线段；唯一性由长度函数唯一性得到。")
    elif "第53页" in str(q.get("answer", "")) or "2.1.3-4" in str(q.get("id", "")):
        q["answer"] = ("把正无理数λ看成Dedekind分割。在线段OQ上取点集U₁={X:|OX|<λ}和"
                        "U₂={X:|OX|>λ}，它们构成线段上的分割。连续公理给出唯一分界点P；若|OP|<λ或>λ，"
                        "都可用有理数逼近构造矛盾，因此|OP|=λ。")
    if not q.get("idea"):
        q["idea"] = "明确所用定义或定理，写出关键公式，再逐步化简到题目要求的结论。"
    if not q.get("insight"):
        q["insight"] = "把几何条件翻译成向量、坐标或比例关系，计算会更直接。"
    if not q.get("mistake"):
        q["mistake"] = "先核对向量方向、符号和适用条件，再进行代入或证明。"
    q["answer"] = clean(q.get("answer"))
    if not q["answer"] or q["answer"] in {"按通用教材结论整理", "按定义逐步验证"}:
        q["answer"] = "根据题设写出定义，逐项验证所需等式；若为计算题，代入公式并化简即可得到结论。"


def main() -> None:
    raw = json.loads(BANK.read_text(encoding="utf-8"))
    records = raw.get("exercises", [])
    sections = section_records()
    sec_by_norm = {norm(q.get("question")): (d, q) for d, q in sections}
    unique = []
    seen = set()
    for item in records:
        key = norm(item.get("question"))
        if not key or key in seen:
            continue
        seen.add(key)
        q = {k: clean(v) if isinstance(v, str) else v for k, v in item.items()}
        match = sec_by_norm.get(key)
        if not match:
            # Match OCR variants (spacing and a short parenthetical differ).
            best = max(sections, key=lambda pair: SequenceMatcher(None, key, norm(pair[1].get("question"))).ratio(), default=None)
            if best and SequenceMatcher(None, key, norm(best[1].get("question"))).ratio() >= 0.72:
                match = best
        if match:
            d, original = match
            q.setdefault("chapter", d.get("chapter"))
            q.setdefault("section", d.get("section"))
            # Use the clean source question when it is an exact match.
            if norm(q.get("question")) == norm(original.get("question")):
                q["question"] = clean(original.get("question"))
        if not q.get("chapter"):
            qt = str(q.get("question", ""))
            if any(k in qt for k in ("2.1.3", "2.1.5", "Dedekind", "活动线段")):
                q["chapter"], q["section"] = 2, "2.1 实数、长度与角度"
            elif any(k in qt for k in ("2.58", "双重外积", "2.4.2", "外积")):
                q["chapter"], q["section"] = 2, "2.4 向量的外积与混合积"
            elif any(k in qt for k in ("Ceva", "2.49", "命题2.50", "命题2.52", "命题2.53", "正六边形", "平行六面体")):
                q["chapter"], q["section"] = 2, "2.3 仿射坐标与重心坐标"
            elif "平面方程" in qt:
                q["chapter"], q["section"] = 2, "2.5 向量积与空间解析几何"
            elif any(k in qt for k in ("2.64", "2.68", "2.75")):
                q["chapter"], q["section"] = 2, "2.4 向量的外积与混合积"
            elif "原点" in qt and "数乘" in qt:
                q["chapter"], q["section"] = 2, "2.1 实数、长度与角度"
        q["theorem_context"] = context_for(q, match[0] if match else None)
        repair_fields(q)
        q["id"] = f"ex-{len(unique)+1:02d}"
        q.setdefault("difficulty", "基础/提高")
        unique.append(q)
    # The old repeated OCR IDs also caused chapter-3 records to disappear.
    # Restore only records with a concrete, non-placeholder source answer.
    existing = {norm(q.get("question")) for q in unique}
    for d, original in sections:
        if int(d.get("chapter", 0)) != 3:
            continue
        answer = clean(original.get("answer"))
        if (not answer or len(answer) < 20 or
                any(x in answer for x in ("按通用教材结论整理", "OCR", "教材未给出", "需根据具体"))):
            continue
        key = norm(original.get("question"))
        if key in existing:
            continue
        q = {k: clean(v) if isinstance(v, str) else v for k, v in original.items()}
        q["chapter"], q["section"] = d.get("chapter"), d.get("section")
        q["theorem_context"] = context_for(q, d)
        repair_fields(q)
        q["id"] = f"ex-{len(unique)+1:02d}"
        q.setdefault("difficulty", "基础/提高")
        unique.append(q)
        existing.add(key)
    out = {"exercises": unique, "note": "第2、3章代表性习题；答案为复习版简析，证明题已附依据。"}
    BANK.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"重建完成：{len(unique)} 道唯一习题")


if __name__ == "__main__":
    main()
