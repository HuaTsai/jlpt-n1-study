# JLPT 文法核心學習系統

> 主目標 **2027/12 N2** ｜ 北極星 **N1**（~2028–2029）｜ 起點 N4 ｜ 每天 1–2 小時
> 文法為核心；語彙（[jwbook](docs/jwbook-integration.md) Anki）/読解/聴解 為最低維持量。

## 怎麼用（每天）

1. 開 Claude Code（本機）或手機 remote-control / 雲端，跟它說「**開始今天的學習**」。
2. AI 會讀 `AGENTS.md` 照流程跑：算今天該複習什麼 → 抽考 → 批改你造的句 → 更新進度 → commit。
3. 學新句型時：拍《文法大全》書頁進 `photos/raw/`，AI 產出筆記＋辨析＋小測＋Anki 卡。

> 核心心法：**讀書用來理解、拍照給 AI 用來整理＋出題、你的手寫留給造句/錯題/辨析/練漢字**。

## 結構

```
AGENTS.md / CLAUDE.md   AI 家教主指令（先讀）
state/                  ★ 機器可讀狀態（唯一事實源）progress/mistakes/config/mocks.json
grammar/{N3,N2,N1}/     句型筆記（front-matter + 人類可讀內文）
辨析比較/{N3,N2,N1}/     近義句型辨析表（N1 真正難點）+ _index.md
練習題/                  AI 出的小測
模考/                    過去題連結 + 成績
四技維持/{読解,聴解}/     維持量日誌
anki/                   文法 Anki 匯入檔 + 設定（deck: JLPT::grammar）
scripts/                furigana.py + 4 支驅動腳本
photos/                 書頁照片（raw 不進 git）
templates/ docs/        範本與文件（含學習計畫、jwbook 整合）
PROGRESS.md 錯題本.md    自動生成/人類閱讀（勿手改）
```

## 兩個 Anki deck

| deck            | 內容                        | 來源                                                                |
| --------------- | --------------------------- | ------------------------------------------------------------------- |
| `japanese`      | 單字 N3–N1（4,634 字+音檔） | jwbook（已完成，沿用）                                              |
| `JLPT::grammar` | 文法句型                    | 本系統 `anki/grammar_import.tsv`（見 `anki/ANKI_SETUP_grammar.md`） |

## 混合部署

- **拍書頁建新句型** → 本機（只有本機讀得到 `photos/`）。
- **在外用手機抽考/批改** → remote-control（本機開著，手機讀本機檔）。
- **關機也要每天自動產清單/題目** → 雲端 routine（只讀 GitHub repo，做 state 可算的事）。
- 紀律：本機收工 `git push`；雲端/手機寫入即 push，回本機先 `git pull` 再匯 Anki。

## 指令

```
python3 scripts/due_today.py                 # 今天該複習什麼
python3 scripts/build_grammar_tsv.py         # 重建文法 Anki 匯入檔
python3 scripts/update_progress.py rebuild   # 重生 PROGRESS.md
```
