#!/usr/bin/env python3
"""由 grammar/**/*.md 的 front-matter 產出 anki/grammar_import.tsv。

沿用 jwbook/scripts/05_build_anki_tsv.py 的 Anki header 約定（#separator、
#notetype、#deck、#columns、#tags column）與 tab 分隔、QUOTE_MINIMAL。
例文(reibun)的 furigana 直接以 Anki 方括號 漢字[よみ] 形式從書本抄入；
furigana.align() 用於 anki.reibun_pairs 提供 (word, reading) 配對時的詞級 ruby。
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_grammar_md import ROOT, load_all_grammar, sort_key  # noqa: E402
from furigana import align  # noqa: E402

OUTPUT_PATH = ROOT / "anki" / "grammar_import.tsv"


def build_reibun(anki: dict) -> str:
    pairs = anki.get("reibun_pairs")
    if pairs:  # [[word, reading], ...] → 用 align() 組成 ruby
        return "".join(align(w, r) for w, r in pairs)
    return anki.get("reibun", "")


def make_tags(fm: dict) -> str:
    tags = [f"g::level::{str(fm.get('level','')).lower()}"]
    for t in fm.get("tags", []) or []:
        tags.append(f"g::tag::{t}")
    return " ".join(tags)


def main():
    rows = sorted(load_all_grammar(), key=sort_key)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as f:
        f.write("#separator:tab\n")
        f.write("#html:false\n")
        f.write("#notetype:jlpt-grammar\n")
        f.write("#deck:JLPT::grammar\n")
        f.write("#columns:pattern\tsetsuzoku\timi\treibun\treibun_zh\tnuance\tsource\ttags\n")
        f.write("#tags column:8\n")
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for fm in rows:
            a = fm.get("anki", {}) or {}
            source = f"{fm.get('level','')} · Track {fm.get('track','')}"
            w.writerow(
                [
                    fm.get("pattern", ""),
                    a.get("setsuzoku", ""),
                    a.get("imi", ""),
                    build_reibun(a),
                    a.get("reibun_zh", ""),
                    a.get("nuance", ""),
                    source,
                    make_tags(fm),
                ]
            )
    print(f"Wrote {len(rows)} grammar cards to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
