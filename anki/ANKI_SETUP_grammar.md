# 文法 Anki 設定（deck: JLPT::grammar）

> 與單字 deck `japanese` 完全分離。匯入檔 `grammar_import.tsv` 由
> `python3 scripts/build_grammar_tsv.py` 產生（每次新增句型後重跑、重新匯入即可）。
>
> ⚠️ 例文 ruby 用 `{{furigana:reibun}}`，需桌面版 **Japanese Support** 外掛
> （`Tools → Add-ons`，code `3918629684`）；AnkiMobile/AnkiDroid 內建支援。

## 1. 建 Note Type `jlpt-grammar`

`Tools → Manage Note Types → Add → Add: Basic → 命名 jlpt-grammar`，
打開 `Fields`，改成這 7 個（順序要對，刪掉預設 Front/Back）：

1. `pattern`
2. `setsuzoku`
3. `imi`
4. `reibun`
5. `reibun_zh`
6. `nuance`
7. `source`

## 2. 卡片模板（`Cards` 按鈕）

### Front

```html
<div class="pattern">{{pattern}}</div>
<div class="hint">接續・意味・例文是什麼？先自己回想再翻面</div>
```

### Back

```html
<div class="pattern">{{pattern}}</div>
<hr />
<div class="reibun">{{furigana:reibun}}</div>
<div class="reibun-zh">{{reibun_zh}}</div>
<div class="block"><b>接續</b>　{{setsuzoku}}</div>
<div class="block"><b>意味</b>　{{imi}}</div>
{{#nuance}}
<div class="nuance">⚠ {{nuance}}</div>
{{/nuance}}
<div class="source">{{source}}</div>
```

### Styling (CSS)

```css
.card {
  font-family: "Hiragino Sans", "Noto Sans CJK JP", sans-serif;
  font-size: 22px;
  text-align: center;
  color: #222;
  background: #fafafa;
  padding: 20px;
}
.pattern {
  font-size: 40px;
  margin: 16px 0;
  color: #1a3c6e;
}
.hint {
  font-size: 13px;
  color: #aaa;
}
.reibun {
  font-size: 26px;
  margin: 14px 0 4px;
}
.reibun ruby rt {
  font-size: 13px;
  color: #777;
}
.reibun-zh {
  font-size: 18px;
  color: #555;
  margin-bottom: 12px;
}
.block {
  font-size: 18px;
  color: #333;
  margin: 6px 0;
  text-align: left;
  display: inline-block;
}
.nuance {
  font-size: 16px;
  color: #b5651d;
  margin: 10px 0;
}
.source {
  position: fixed;
  bottom: 8px;
  right: 12px;
  font-size: 11px;
  color: #bbb;
  font-family: monospace;
}

/* Dark mode */
.card.nightMode,
.card.night_mode {
  color: #e8e8e8;
  background: #1e1e1e;
}
.nightMode .pattern {
  color: #8ab4f8;
}
.nightMode .reibun ruby rt {
  color: #b0b0b0;
}
.nightMode .reibun-zh {
  color: #cfcfcf;
}
.nightMode .block {
  color: #ededed;
}
.nightMode .nuance {
  color: #e0a060;
}
.nightMode .source {
  color: #666;
}
```

## 3. 建 Deck

`Decks → Create Deck → 命名 JLPT::grammar`（`::` 會成為 `JLPT` 下的子牌組）。

## 4. FSRS Preset（`JLPT::grammar` 的 Options 齒輪）

| 設定                  | 值                                    |
| --------------------- | ------------------------------------- |
| FSRS                  | ✅                                    |
| Desired retention     | `0.9`                                 |
| Maximum interval      | `36500`                               |
| Learning steps        | `1m 10m`                              |
| Relearning steps      | `10m`                                 |
| **New cards/day**     | **`5`**（文法資訊密度高，比單字少）   |
| Maximum reviews/day   | `9999`                                |
| New card gather order | `Ascending position`（N3→N2→N1 先後） |

## 5. 匯入

1. `File → Import` 選 `anki/grammar_import.tsv`。
2. Anki 會讀 header 內的 `#notetype:jlpt-grammar`、`#deck:JLPT::grammar`、`#tags column:8`。
3. 確認欄位對應（pattern→pattern…），按 Import。
4. **重匯不會重複**：Anki 以第一欄(pattern)為 key，更新既有卡、新增新卡。

## tag 篩選（集中練近義組）

`Browse` 搜尋：

- `deck:JLPT::grammar tag:g::level::n1` — 只練 N1
- `tag:g::tag::時間` — 練同主題（例：時間相關句型一起辨析）

## 同步

`File → Sync`（Y）；文法卡無音檔，同步很快。手機登入同帳號自動下載。
