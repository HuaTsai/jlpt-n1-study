"""Convert (word, reading) to Anki ruby format.

Anki rules:
  - "漢字[よみ]" renders ruby
  - A space must precede a kanji block that isn't at the start
  - Plain kana stays as-is

Examples:
  父親 + ちちおや       -> 父親[ちちおや]
  食べる + たべる       -> 食[た]べる
  一人っ子 + ひとりっこ -> 一人[ひとり]っ 子[こ]
"""
import re

# CJK ideographs (basic + ext A) + repetition mark 々
_KANJI_RE = re.compile(r"[々一-龯㐀-䶿]")


def _is_kanji(c: str) -> bool:
    return bool(_KANJI_RE.match(c))


def _blockify(word: str):
    """Split word into [(type, text), ...] where type ∈ {'kanji', 'other'}."""
    blocks = []
    cur_type, cur_text = None, ""
    for c in word:
        t = "kanji" if _is_kanji(c) else "other"
        if t == cur_type:
            cur_text += c
        else:
            if cur_text:
                blocks.append((cur_type, cur_text))
            cur_type, cur_text = t, c
    if cur_text:
        blocks.append((cur_type, cur_text))
    return blocks


def align(word: str, reading: str) -> str:
    """Produce Anki ruby string. Returns plain word if alignment fails or unnecessary."""
    if not reading:
        return word
    if not any(_is_kanji(c) for c in word):
        return word  # pure kana, no ruby needed
    if word == reading:
        return word

    blocks = _blockify(word)
    out = []
    rpos = 0
    n = len(blocks)
    for i, (t, text) in enumerate(blocks):
        if t == "other":
            idx = reading.find(text, rpos)
            if idx < 0:
                # Reading doesn't contain expected kana — fallback to whole-word ruby
                return f"{word}[{reading}]"
            rpos = idx + len(text)
            out.append(text)
        else:  # kanji
            # find next "other" block to determine where this kanji's reading ends
            next_anchor = None
            for j in range(i + 1, n):
                if blocks[j][0] == "other":
                    next_anchor = blocks[j][1]
                    break
            if next_anchor is None:
                kanji_reading = reading[rpos:]
                rpos = len(reading)
            else:
                end = reading.find(next_anchor, rpos)
                if end < 0:
                    return f"{word}[{reading}]"
                kanji_reading = reading[rpos:end]
                rpos = end
            if not kanji_reading:
                return f"{word}[{reading}]"
            prefix = "" if i == 0 else " "
            out.append(f"{prefix}{text}[{kanji_reading}]")
    return "".join(out)


if __name__ == "__main__":
    cases = [
        ("父親", "ちちおや"),
        ("食べる", "たべる"),
        ("一人っ子", "ひとりっこ"),
        ("鼻水", "はなみず"),
        ("ずるい", "ずるい"),
        ("協力", "きょうりょく"),
        ("お父さん", "おとうさん"),
        ("食べ物", "たべもの"),
        ("引っ越す", "ひっこす"),
        ("好かれる", "すかれる"),
    ]
    for w, r in cases:
        print(f"{w:10s} + {r:10s} -> {align(w, r)}")
