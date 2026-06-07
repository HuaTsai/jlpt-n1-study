# 單字側現況（jwbook 整合備忘）

> 給雲端/手機 session：單字支柱由獨立專案 `/home/hua/dev/jwbook/` 負責，**已完成**。
> 雲端讀不到 jwbook 本體也沒關係——你不需要動它，這裡記錄現況即可。

## 單字 Anki 現況

- 來源：眾文《新日檢必考單字》N3+N2+N1。
- 規模：**4,634 個唯一單字**（N3 ~1,392、N2 ~1,545、N1 ~1,849），含 4,633 個 MP3 音檔。
- Anki：note type `japanese`（欄位 word/meaning/hinshi/transitivity/audio/source），deck `japanese`，tag `source::n3|n2|n1`，FSRS、每日 20 新卡、Ascending position（N3 先出）。
- 翻譯為繁體中文（台灣用語），讀音來自 JMdict，例文無（設計上即時查）。

## 與文法系統的關係

- **完全分離**：文法卡走獨立 deck `JLPT::grammar` + note type `jlpt-grammar`，tag 前綴 `g::`，不與單字 `source::` 衝突。
- **不複用單字音檔**：jwbook 的 mp3 以「書頁 id」為鍵，無「句型/例句」對應，故文法卡不放單字音檔。
- **唯一複用**：`scripts/furigana.py`（`align()` 純函式）已複製進本 repo，供詞級 ruby 對齊。

## 若需重建單字卡（少見）

回本機操作 jwbook：其 `scripts/` 為 5 階段管線，產物 `build/anki_import.tsv` + `media/`；設定見 `jwbook/build/ANKI_SETUP.md`。**本文法 repo 不該觸碰它。**
