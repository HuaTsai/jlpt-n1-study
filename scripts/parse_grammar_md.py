#!/usr/bin/env python3
"""解析 grammar/**/*.md 的 YAML front-matter，並提供共用 helper。

front-matter 介於開頭的 '---' 圍欄之間。優先用 PyYAML；若環境沒有
PyYAML（例如全新雲端 session），退回一個只涵蓋本專案 schema 的極簡
解析器（純量、flow list [a,b]、引號字串、單層巢狀 anki: 映射）。

同時提供路徑常數、JSON 讀寫、grammar 檔探索與排序，供
build_grammar_tsv.py / update_progress.py / due_today.py 匯入。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAMMAR_DIR = ROOT / "grammar"
STATE_DIR = ROOT / "state"
LEVEL_ORDER = {"N5": 0, "N4": 1, "N3": 2, "N2": 3, "N1": 4}


# ---------------- front-matter ----------------
def split_frontmatter(text: str):
    """回傳 (frontmatter_str, body_str)；無 front-matter 時 fm 為空字串。"""
    if text.startswith("﻿"):
        text = text[1:]
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.DOTALL)
    if not m:
        return "", text
    return m.group(1), m.group(2)


def parse_frontmatter(text: str) -> dict:
    fm, _ = split_frontmatter(text)
    if not fm.strip():
        return {}
    try:
        import yaml  # type: ignore

        return yaml.safe_load(fm) or {}
    except Exception:
        return _fallback_fm(fm)


def _parse_scalar(v: str):
    v = v.strip()
    if v == "":
        return ""
    if (v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'"):
        return v[1:-1]
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [_parse_scalar(x) for x in _split_flow(inner)] if inner else []
    return v


def _split_flow(inner: str):
    out, buf, q = [], "", None
    for c in inner:
        if q:
            buf += c
            if c == q:
                q = None
        elif c in "\"'":
            q = c
            buf += c
        elif c == ",":
            out.append(buf)
            buf = ""
        else:
            buf += c
    if buf.strip():
        out.append(buf)
    return out


def _fallback_fm(fm: str) -> dict:
    data: dict = {}
    cur_map = None
    for raw in fm.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        key, sep, val = raw.strip().partition(":")
        if not sep:
            continue
        key, val = key.strip(), val.strip()
        if val and val[0] not in "\"'[":  # strip inline comment on unquoted scalars
            val = re.split(r"\s+#", val, 1)[0].strip()
        if indent == 0:
            if val == "":
                cur_map = key
                data[key] = {}
            else:
                data[key] = _parse_scalar(val)
                cur_map = None
        elif cur_map is not None and isinstance(data.get(cur_map), dict):
            data[cur_map][key] = _parse_scalar(val)
    return data


# ---------------- grammar 檔 ----------------
def parse_grammar_file(path) -> dict:
    fm = parse_frontmatter(Path(path).read_text(encoding="utf-8"))
    fm["_path"] = str(path)
    return fm


def load_all_grammar() -> list[dict]:
    out = []
    for p in sorted(GRAMMAR_DIR.rglob("*.md")):
        fm = parse_grammar_file(p)
        if fm.get("id"):
            out.append(fm)
    return out


def sort_key(fm: dict):
    lvl = LEVEL_ORDER.get(fm.get("level", ""), 9)
    m = re.search(r"(\d+)", str(fm.get("id", "")))
    return (lvl, int(m.group(1)) if m else 0)


# ---------------- JSON IO ----------------
def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_json(path, data):
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    rows = load_all_grammar()
    print(f"解析到 {len(rows)} 個句型：")
    for fm in sorted(rows, key=sort_key):
        a = fm.get("anki", {}) or {}
        print(f"  {fm['id']:8s} {fm.get('level',''):3s} {fm.get('pattern','')}")
        print(f"      reibun: {a.get('reibun','(無)')}")
