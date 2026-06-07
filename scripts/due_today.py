#!/usr/bin/env python3
"""印出今天到期該複習的句型（next_review <= today）。

用法：due_today.py [--date YYYY-MM-DD]
AI 每日 SOP 第一步會跑（或模擬）這支，決定今天要抽考哪些。
"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_grammar_md import STATE_DIR, load_json, LEVEL_ORDER  # noqa: E402


def main():
    argv = sys.argv[1:]
    today = date.today().isoformat()
    for i, a in enumerate(argv):
        if a == "--date" and i + 1 < len(argv):
            today = argv[i + 1]

    prog = load_json(STATE_DIR / "progress.json")
    due = [p for p in prog["patterns"] if p.get("next_review", "9999") <= today]
    due.sort(key=lambda p: (p.get("next_review", ""), LEVEL_ORDER.get(p.get("level", ""), 9)))

    if not due:
        print(f"今天（{today}）沒有到期的句型 🎉  可以學新句型或做読解/聴解。")
        return

    print(f"今天（{today}）該複習 {len(due)} 個句型：")
    for p in due:
        overdue = "（逾期）" if p.get("next_review", "") < today else ""
        print(
            f"  - {p['id']} {p.get('pattern','')}  [{p.get('level','')}] "
            f"stage {p.get('srs_stage',0)}/5  due {p.get('next_review','')}{overdue}"
        )
    n = len(due)
    print(f"\n建議抽考題數：{min(max(n * 2, 5), 15)} 題（含 1–2 題近義辨析）")


if __name__ == "__main__":
    main()
