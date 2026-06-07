#!/usr/bin/env python3
"""更新 state/progress.json 的 SRS 並反向生成 PROGRESS.md。

用法：
  update_progress.py learn <id> [--date YYYY-MM-DD]   # 學新句型（從 grammar md 帶入）
  update_progress.py pass  <id> [--date YYYY-MM-DD]   # 複習答對 → 升一階
  update_progress.py fail  <id> [--date YYYY-MM-DD]   # 複習答錯 → 退一階、隔天再考
  update_progress.py rebuild                          # 只重生 PROGRESS.md

SRS：stage 0..archive 對應 config.json 的 srs_intervals_days（+1/+3/+7/+14/+30/+60）。
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_grammar_md import (  # noqa: E402
    ROOT,
    STATE_DIR,
    load_json,
    save_json,
    load_all_grammar,
    sort_key,
)

PROGRESS = STATE_DIR / "progress.json"
CONFIG = STATE_DIR / "config.json"
PROGRESS_MD = ROOT / "PROGRESS.md"


def opt_date(argv):
    for i, a in enumerate(argv):
        if a == "--date" and i + 1 < len(argv):
            return argv[i + 1]
    return date.today().isoformat()


def add_days(d: str, n: int) -> str:
    y, m, dd = map(int, d.split("-"))
    return (date(y, m, dd) + timedelta(days=n)).isoformat()


def get_intervals():
    cfg = load_json(CONFIG)
    iv = {int(k): int(v) for k, v in cfg.get("srs_intervals_days", {}).items()}
    if not iv:
        iv = {0: 1, 1: 3, 2: 7, 3: 14, 4: 30, 5: 60}
    return iv, int(cfg.get("srs_archive_stage", max(iv)))


def find(prog, pid):
    return next((p for p in prog["patterns"] if p["id"] == pid), None)


def grammar_meta(pid):
    return next((fm for fm in load_all_grammar() if fm.get("id") == pid), None)


def cmd_learn(prog, pid, today, iv, archive):
    p = find(prog, pid)
    if p is None:
        meta = grammar_meta(pid)
        if not meta:
            sys.exit(f"!! 找不到 {pid} 的 grammar md，無法 learn")
        p = {
            "id": pid,
            "pattern": meta.get("pattern", ""),
            "level": meta.get("level", ""),
            "track": meta.get("track", ""),
            "learned_date": today,
            "srs_stage": 0,
            "next_review": add_days(today, iv[0]),
            "lapses": 0,
            "confusable_with": meta.get("confusable_with", []) or [],
            "history": [],
        }
        prog["patterns"].append(p)
    else:
        p["learned_date"] = today
        p["srs_stage"] = 0
        p["next_review"] = add_days(today, iv[0])
    print(f"learn {pid} → stage 0, next {p['next_review']}")


def cmd_pass(prog, pid, today, iv, archive):
    p = find(prog, pid) or sys.exit(f"!! {pid} 不在 progress.json")
    p["srs_stage"] = min(p.get("srs_stage", 0) + 1, archive)
    p["next_review"] = add_days(today, iv.get(p["srs_stage"], iv[max(iv)]))
    p.setdefault("history", []).append({"date": today, "result": "pass"})
    print(f"pass {pid} → stage {p['srs_stage']}, next {p['next_review']}")


def cmd_fail(prog, pid, today, iv, archive):
    p = find(prog, pid) or sys.exit(f"!! {pid} 不在 progress.json")
    p["srs_stage"] = max(p.get("srs_stage", 0) - 1, 0)
    p["next_review"] = add_days(today, 1)
    p["lapses"] = p.get("lapses", 0) + 1
    p.setdefault("history", []).append({"date": today, "result": "fail"})
    print(f"fail {pid} → stage {p['srs_stage']}, next {p['next_review']}, lapses {p['lapses']}")


def rebuild_md(prog):
    cfg = load_json(CONFIG)
    pats = sorted(prog["patterns"], key=sort_key)
    L = []
    L.append("# 進度追蹤\n")
    L.append("> 由 `scripts/update_progress.py` 自動生成；**請勿手改**，要改請改 `state/progress.json` 或用腳本。\n")
    L.append("## 概況\n")
    L.append(
        f"- 目標：**{cfg.get('target_level','?')}**（{cfg.get('exam_date','?')}）"
        f"｜北極星：{cfg.get('north_star','?')}（{cfg.get('n1_target','')}）"
    )
    L.append(f"- 目前級別：{prog.get('current_level','?')}")
    L.append(f"- 已學句型：{len(pats)}")
    L.append(f"- 更新：{prog.get('updated','')}\n")
    L.append("## 已學句型（SRS 排程）\n")
    L.append("| 句型 | 級別 | 學習日 | 階段 | 下次複習 | lapses |")
    L.append("|---|---|---|---|---|---|")
    for p in pats:
        L.append(
            f"| {p.get('pattern','')} | {p.get('level','')} | {p.get('learned_date','')} "
            f"| {p.get('srs_stage',0)}/5 | {p.get('next_review','')} | {p.get('lapses',0)} |"
        )
    L.append("")
    L.append("## 四技進度（別只顧文法）\n")
    L.append("- **文法**：見上表（本系統主線）")
    L.append("- **語彙**：jwbook Anki（N3–N1 共 4,634 字，每日 20 新卡）")
    L.append("- **読解**：`四技維持/読解/読解日誌.md`（NHK Easy / Watanoc）")
    L.append("- **聴解**：`四技維持/聴解/聴解日誌.md`（書 Track 影子跟讀 / podcast）")
    L.append("")
    PROGRESS_MD.write_text("\n".join(L), encoding="utf-8")


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return
    cmd, today = argv[0], opt_date(argv)
    iv, archive = get_intervals()
    prog = load_json(PROGRESS)
    handlers = {"learn": cmd_learn, "pass": cmd_pass, "fail": cmd_fail}
    if cmd in handlers:
        if len(argv) < 2:
            sys.exit(f"!! 用法：update_progress.py {cmd} <id>")
        handlers[cmd](prog, argv[1], today, iv, archive)
        prog["updated"] = today
        save_json(PROGRESS, prog)
    elif cmd != "rebuild":
        sys.exit(f"!! 未知指令 {cmd}")
    rebuild_md(prog)
    print(f"已更新 {PROGRESS_MD.name}")


if __name__ == "__main__":
    main()
