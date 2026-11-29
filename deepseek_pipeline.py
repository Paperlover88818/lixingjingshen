#!/usr/bin/env python3
"""Turn OCR JSONL from the geometry textbook into compact study content.

The script intentionally keeps the API key out of source files and browser code.
It uses the DeepSeek OpenAI-compatible endpoint and writes Markdown/JSON artifacts
that the static site can consume.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path


SYSTEM = """你是一名严谨的解析几何教师。只依据提供的教材 OCR 内容整理第二章和第三章。不要臆造教材没有出现的定义、定理、公式或题目。OCR 不清楚时标记待核对。内容必须简洁，适合复习网页。"""


def call_deepseek(prompt: str, model: str, base_url: str, key: str, temperature: float = 0.1) -> str:
    body = {
        "model": model,
        "temperature": temperature,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                data = json.load(response)
            return data["choices"][0]["message"]["content"]
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
            if attempt == 3:
                raise RuntimeError(f"DeepSeek request failed: {exc}") from exc
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def load_pages(path: Path) -> list[dict]:
    pages = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            item = json.loads(line)
            if item.get("text", "").strip():
                pages.append({"page": item["page"], "text": item["text"]})
    return pages


def compact_index(pages: list[dict]) -> str:
    return "\n\n".join(f"[页码 {p['page']}]\n{p['text'][:1100]}" for p in pages)


def parse_json(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, flags=re.S)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def textbook_scope(pages: list[dict]) -> list[dict]:
    """Use repeated running headers to avoid sending unrelated chapters."""
    def first_page_needling(*terms: str, after: int = 0) -> int | None:
        for item in pages:
            if item["page"] <= after:
                continue
            normalized = item["text"].replace(" ", "").replace("\n", "")
            if all(term in normalized for term in terms):
                return item["page"]
        return None

    ch2 = first_page_needling("第二章", "向量代数", after=20)
    ch3 = first_page_needling("第三章", "二次曲线", after=(ch2 or 20))
    ch4 = first_page_needling("第四章", "变换群", after=(ch3 or 20))
    if ch2 and ch3 and ch4:
        return [p for p in pages if ch2 <= p["page"] < ch4]
    return pages
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("ocr", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", default=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"))
    parser.add_argument("--base-url", default=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))
    parser.add_argument("--max-pages", type=int, default=0, help="For testing; 0 means all OCR pages")
    args = parser.parse_args()

    key = os.getenv("DEEPSEEK_API_KEY")
    if not key:
        raise SystemExit("DEEPSEEK_API_KEY is not available. Set it in the same terminal before running this script.")
    pages = textbook_scope(load_pages(args.ocr))
    if args.max_pages:
        pages = pages[: args.max_pages]
    if not pages:
        raise SystemExit("OCR file contains no text pages.")

    args.output.mkdir(parents=True, exist_ok=True)
    # Do not send all 396 pages in one request. First collect headings in small
    # windows, then ask for one compact merged chapter map.
    headings_cache = args.output / "headings.json"
    if headings_cache.exists():
        heading_hits = json.loads(headings_cache.read_text(encoding="utf-8"))
        print(f"使用已缓存标题索引：{len(heading_hits)} 条", flush=True)
    else:
        heading_hits = []
        for offset in range(0, len(pages), 30):
            block = pages[offset : offset + 30]
            heading_prompt = f"""从下面 OCR 页面中找出章节标题、小节标题和目录标题，重点找第二章、第三章及其小节。只返回 JSON：
{{"headings":[{{"page":0,"level":"chapter|section|toc","number":"","title":""}}]}}
不要猜测；不确定的标题省略。

OCR 页面：
{compact_index(block)}"""
            heading_text = call_deepseek(heading_prompt, args.model, args.base_url, key)
            heading_json = parse_json(heading_text)
            if heading_json:
                heading_hits.extend(heading_json.get("headings", []))
            print(f"标题识别：{min(offset + 30, len(pages))}/{len(pages)} 页窗口", flush=True)
        headings_cache.write_text(json.dumps(heading_hits, ensure_ascii=False, indent=2), encoding="utf-8")

    index_path = args.output / "chapter-index.json"
    if index_path.exists():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        print("使用已缓存章节索引", flush=True)
    else:
        merge_prompt = f"""根据下面的教材标题索引，识别第二章和第三章的起止页码，并列出每章小节。只返回 JSON：
{{"chapters":[{{"number":2,"title":"","start_page":0,"end_page":0,"sections":[{{"title":"","start_page":0,"end_page":0}}]}},{{"number":3,"title":"","start_page":0,"end_page":0,"sections":[]}}]}}
页码必须使用 PDF 页码；无法确定时填 0，不要猜测。

标题索引：
{json.dumps(heading_hits, ensure_ascii=False)}"""
        index_text = call_deepseek(merge_prompt, args.model, args.base_url, key)
        index = parse_json(index_text)
        if not index:
            (args.output / "chapter-index-raw.md").write_text(index_text, encoding="utf-8")
            raise SystemExit("DeepSeek did not return valid JSON for the chapter index; raw output was saved.")
        index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")

    pages_by_number = {p["page"]: p["text"] for p in pages}
    manifest = {"chapters": [], "generated_by": "DeepSeek", "source": "101教材 几何学"}
    all_exercises = []
    for chapter in index.get("chapters", []):
        if chapter.get("number") not in (2, 3):
            continue
        chapter_dir = args.output / f"chapter-{chapter['number']:02d}"
        chapter_dir.mkdir(exist_ok=True)
        chapter_record = {"number": chapter["number"], "title": chapter.get("title", ""), "sections": []}
        for section_no, section in enumerate(chapter.get("sections", []), 1):
            start, end = int(section.get("start_page", 0)), int(section.get("end_page", 0))
            source = "\n\n".join(f"[页码 {p}]\n{pages_by_number.get(p, '')}" for p in range(start, end + 1))
            out_file = chapter_dir / f"section-{section_no:02d}.json"
            if out_file.exists():
                try:
                    cached = json.loads(out_file.read_text(encoding="utf-8"))
                    if isinstance(cached, dict) and cached.get("chapter") == chapter["number"]:
                        chapter_record["sections"].append({"title": section.get("title", ""), "file": str(out_file.relative_to(args.output))})
                        print(f"跳过已完成：第{chapter['number']}章 第{section_no}节", flush=True)
                        continue
                except json.JSONDecodeError:
                    pass
            prompt = f"""整理教材第{chapter['number']}章“{chapter.get('title','')}”的第{section_no}节“{section.get('title','')}”。

只输出 JSON，字段必须为：
{{"chapter":{chapter['number']},"section":"","pages":[0],"concepts":[{{"name":"","definition":"","note":""}}],"theorems":[{{"name":"","condition":"","conclusion":"","use":"","mistake":""}}],"strategy":[""],"exercises":[{{"id":"","source":"","question":"","type":"","knowledge":"","idea":"","answer":"","insight":"","mistake":""}}]}}

要求：概念和定理只保留核心内容；习题只选教材作业题/课后习题中最有代表性的 2—5 道；题目、页码、题号不能凭空编造；解析简洁但要有关键步骤；看不清处写“待核对”。

本节 OCR：
{source}"""
            print(f"开始整理：第{chapter['number']}章 第{section_no}节 {section.get('title','')}", flush=True)
            result_text = call_deepseek(prompt, args.model, args.base_url, key)
            result = parse_json(result_text) or {"raw": result_text, "chapter": chapter["number"], "section": section.get("title", "")}
            out_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"已完成：第{chapter['number']}章 第{section_no}节", flush=True)
            all_exercises.extend(result.get("exercises", []))
            chapter_record["sections"].append({"title": section.get("title", ""), "file": str(out_file.relative_to(args.output))})
        summary_path = chapter_dir / "summary.json"
        if not summary_path.exists():
            section_payload = []
            for entry in chapter_record["sections"]:
                data = json.loads((args.output / entry["file"]).read_text(encoding="utf-8"))
                section_payload.append({"section": data.get("section", entry["title"]), "concepts": data.get("concepts", []), "theorems": data.get("theorems", []), "strategy": data.get("strategy", [])})
            summary_prompt = f"""请根据第二章或第三章各小节的已整理内容，生成简洁章节总览。只返回 JSON：
{{"chapter":{chapter['number']},"title":"{chapter.get('title','')}","core_problem":"","structure":[""],"must_know":{{"concepts":[""],"theorems":[""],"formulas":[""],"methods":[""]}},"checklist":[""]}}
要求：只总结输入内容，不增加教材外知识；每项尽量短；结构用箭头或短句表示。

各小节：
{json.dumps(section_payload, ensure_ascii=False)}"""
            print(f"生成第{chapter['number']}章总览", flush=True)
            summary = parse_json(call_deepseek(summary_prompt, args.model, args.base_url, key)) or {"chapter": chapter["number"], "title": chapter.get("title", ""), "raw": "待核对"}
            summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        chapter_record["summary"] = str(summary_path.relative_to(args.output))
        manifest["chapters"].append(chapter_record)
    bank_path = args.output / "exercise-bank.json"
    if not bank_path.exists():
        bank_prompt = f"""请从下面第二、三章候选题中建立精简习题库。只返回 JSON：{{"exercises":[{{"id":"","chapter":0,"section":"","source":"","question":"","type":"","difficulty":"基础|提高|综合","knowledge":"","idea":"","answer":"","insight":"","mistake":""}}]}}
每个核心知识点保留 1—3 道；只使用输入中的题目，不要改写题意或臆造来源；保留关键步骤但不要写长篇证明。

候选题：
{json.dumps(all_exercises, ensure_ascii=False)}"""
        print("生成精简习题库", flush=True)
        bank = parse_json(call_deepseek(bank_prompt, args.model, args.base_url, key)) or {"exercises": all_exercises}
        bank_path.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote structured content to {args.output}")


if __name__ == "__main__":
    main()
