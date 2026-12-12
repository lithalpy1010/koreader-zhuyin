# KOReader 繁簡注音輸入法鍵盤（Zhuyin / Bopomofo Keyboard）

[![KOReader](https://img.shields.io/badge/KOReader-Keyboard%20Layout-blue)](https://github.com/koreader/koreader)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

[English Documentation](README.en.md)

> [!IMPORTANT]
> 本鍵盤透過取代 KOReader 的 `zh_keyboard.lua` 運作，請務必先備份原始檔案。目前僅於 **2022 Kindle Scribe** 實機測試通過；理論上也適用於其他可存取 `koreader/frontend/` 目錄的裝置（如其他 Kindle 機型、Kobo、PocketBook、Linux 桌面版等），歡迎回報各機型測試結果。

這是一套專為 [KOReader](https://github.com/koreader/koreader) 打造的**大千式注音輸入法鍵盤佈局**，可直接取代 KOReader 原生的筆畫輸入鍵盤（`zh_keyboard.lua`），並支援在**同一個輸入介面中隨時一鍵切換「繁體中文」與「簡體中文」輸出**。

<p align="center">
  <img src="docs/demo.jpg" alt="KOReader 繁簡注音鍵盤實機展示（於同一搜尋欄輸入「頭號头号」）" width="460">
</p>

## 功能特色

- **標準大千式注音排列**：41 個注音符號與聲調完整呈現於主鍵盤，無須翻頁找聲母或韻母。
- **單鍵即時切換繁／簡輸出**：使用同一套注音輸入邏輯，透過左下角 `簡` / `繁` 鍵在兩份字表間即時切換，同一輸入欄即可混打繁簡字（例如搜尋簡體電子書或做繁體筆記）。
- **頂部 10 格候選字列**：即時列出符合注音的候選字，搭配左右 `‹` / `›` 鍵翻頁（單一讀音最多支援 300 個候選字）。
- **輕聲前後輸入皆相容**：無論習慣將輕聲 `˙` 打在音節前或音節後皆可辨識。
- **不改動 KOReader 原生引擎**：透過獨立的 `zhuyin_ime.lua` 擴充候選字列與暫存顯示功能，完全不修改原生的 `generic_ime.lua`。
- **可自訂字表與字頻**：隨附 Python 腳本 `scripts/build_zhuyin_data.py`，可依需求重新產生字表、自訂常用字頻排序或修正台灣習慣讀音。

## 鍵盤配置一覽

```text
[‹] 候選字1 候選字2 候選字3 候選字4 候選字5 候選字6 候選字7 候選字8 候選字9 候選字10 [›]
 ㄅ  ㄉ  ˇ   ˋ   ㄓ  ˊ   ˙   ㄚ  ㄞ  ㄢ  ㄦ  ⌫
 ㄆ  ㄊ  ㄍ  ㄐ  ㄔ  ㄗ  ㄧ  ㄛ  ㄟ  ㄣ  ←   →
 ㄇ  ㄋ  ㄎ  ㄑ  ㄕ  ㄘ  ㄨ  ㄜ  ㄠ  ㄤ  [ 清除 ]
 ㄈ  ㄌ  ㄏ  ㄒ  ㄖ  ㄙ  ㄩ  ㄝ  ㄡ  ㄥ  ，  。
123 🌐  簡   [          空格          ]  ？  ！  ↵
```

- 按下 `123` 可切換至數字、全形中文標點與常用半形符號層。
- `簡` / `繁` 鍵位於 `🌐`（地球鍵）與 `空格` 之間。

## 專案檔案結構

| 路徑 | 說明 | 是否需複製到裝置 |
| --- | --- | :---: |
| `keyboardlayouts/zh_keyboard.lua` | 注音鍵盤佈局與候選字列邏輯（取代 KOReader 原生 `zh_keyboard.lua`） | 是 |
| `keyboardlayouts/zhuyin_ime.lua` | 注音輸入引擎（基於 KOReader `generic_ime.lua` 擴充，原檔不動） | 是 |
| `keyboardlayouts/zh_zhuyin_data.lua` | 繁體中文字表（Big5，約 13,051 字 / 1,478 組注音編碼） | 是 |
| `keyboardlayouts/zh_zhuyin_data_simp.lua` | 簡體中文字表（GB2312，約 6,763 字 / 1,401 組注音編碼；若省略則僅輸出繁體） | 是（建議） |
| `scripts/build_zhuyin_data.py` | 於電腦上重新產生／自訂繁簡注音字表的 Python 腳本 | 否 |
| `scripts/requirements.txt` | 字表產生腳本的 Python 相依套件（`pypinyin`） | 否 |

## 安裝方式

> [!IMPORTANT]
> 本鍵盤透過取代 KOReader 的 `zh_keyboard.lua` 運作，請務必先備份原始檔案。已實測於 **Kindle**，並適用於可存取 `koreader/frontend/` 目錄的裝置（如 Kindle、Kobo、PocketBook、Linux 桌面版等）。

1. **下載檔案**：前往 [Releases](https://github.com/lithalpy1010/koreader-zhuyin/releases) 下載最新壓縮檔（`koreader-zhuyin-v*.zip`），或於專案首頁點右上角 **`<> Code` → `Download ZIP`** 下載整個專案後，取出其中的 `keyboardlayouts/` 資料夾。
2. **備份原檔**：在裝置上找到 KOReader 的鍵盤佈局目錄，先將原本的 `zh_keyboard.lua` 備份（例如改名為 `zh_keyboard.lua.bak`）：
   - **Kindle**：`koreader/frontend/ui/data/keyboardlayouts/`（裝置內路徑 `/mnt/us/koreader/frontend/ui/data/keyboardlayouts/`）
   - **Kobo**：`.adds/koreader/frontend/ui/data/keyboardlayouts/`
   - **PocketBook**：`applications/koreader/frontend/ui/data/keyboardlayouts/`
   - **Linux / 桌面版**：`<koreader 安裝目錄>/frontend/ui/data/keyboardlayouts/`
3. **複製檔案**：將 `keyboardlayouts/` 中的 4 個 `.lua` 檔案全部複製到上述 `keyboardlayouts/` 目錄內（覆蓋原有的 `zh_keyboard.lua`）：
   - `zh_keyboard.lua`
   - `zhuyin_ime.lua`
   - `zh_zhuyin_data.lua`
   - `zh_zhuyin_data_simp.lua`
4. **重啟 KOReader**：重新啟動 KOReader，在輸入介面點擊 `🌐`（地球鍵）切換至中文鍵盤即可開始使用。

> [!TIP]
> 若於鍵盤語言選單中尚未啟用中文鍵盤，請先在 KOReader 的「設定 → 鍵盤 → 鍵盤語言」中勾選中文（`中文`）。

## 使用方式

### 繁體／簡體切換
- **預設為繁體模式**：每次開啟鍵盤皆預設輸出繁體中文，左下角切換鍵顯示 **`簡`**。
- **切換為簡體模式**：點擊 **`簡`** 後按鍵會反白並改顯示 **`繁`**，此時輸出簡體中文；再次點擊即切回繁體。

### 輸入與選字操作
- **拼讀與選字**：例如輸入 `ㄑㄧˊ` 時，輸入欄會先顯示注音符號 `ㄑㄧˊ`，上方候選字列會顯示 `其、奇、期、齊…`，直接點選候選字即可取代注音完成輸入。
- **翻頁選字**：點擊候選字列兩側的 `‹` / `›` 切換頁次。
- **一聲與快速上字**：按 `空格` 會直接輸入最優先候選字；一聲字不需輸入聲調符號，拼完注音直接按 `空格` 即可。
- **清除未完成注音**：按 **`清除`** 會取消目前尚未選字的注音（若目前無待選注音則無動作）。
- **逐字刪除**：按 **`⌫`（退格鍵）** 會一次刪除一個注音符號。
- **連續輸入多個音**：
  - 打完一個音若未手動點選候選字就直接輸入下一個音，前一個音會自動套用其最優先候選字。
  - 若希望每個字都自行挑選，請在每個音打完後直接點選上方候選字列。
  - 若於連續輸入中途按退格鍵，程式會將尚未分隔的前一音還原回注音狀態供重新選字（此邊界情境建議依實際使用體驗為主）。
- **行內候選預覽（選用）**：鍵盤選單內提供 `Show candidates in the text` 選項（預設關閉，改由上方候選字列顯示）。

## 自訂或重新產生字表（選用）

專案內的 `zh_zhuyin_data.lua` 與 `zh_zhuyin_data_simp.lua` 皆已預先產生，一般使用者無須執行此步驟。若你想自訂字頻順序、補入特定台灣讀音或只保留單一字集，可在電腦上使用 `scripts/build_zhuyin_data.py` 重新產生：

```bash
# 1. 安裝相依套件
python3 -m pip install -r scripts/requirements.txt

# 2. 同時產生繁體（Big5）與簡體（GB2312）兩份完整字表
python3 scripts/build_zhuyin_data.py --split --outdir keyboardlayouts
```

### 進階參數

```bash
# 套用自訂常用字頻表（最常用字排在前面，可每行一字或空白分隔）
python3 scripts/build_zhuyin_data.py --split --freq my_freq.txt --outdir keyboardlayouts

# 只產生單一字集（big5 / gb2312 / both）
python3 scripts/build_zhuyin_data.py --charset big5 -o keyboardlayouts/zh_zhuyin_data.lua

# 產生輕量測試用字表（無需安裝 pypinyin）
python3 scripts/build_zhuyin_data.py --split --starter --outdir keyboardlayouts
```

若某些字的讀音因 `pypinyin` 預設偏中國大陸讀音而需要調整（例如腳本內已預設修正「血、垃、圾」），可直接編輯 `scripts/build_zhuyin_data.py` 中的 `EXTRA` 字典後重新執行腳本，再將產生的 `.lua` 覆蓋到裝置即可。

## 注意事項與常見問題

- **更新 KOReader 後注音鍵盤消失？**  
  KOReader 在進行版本更新時會覆寫 `frontend/ui/data/keyboardlayouts/zh_keyboard.lua`，更新完成後只需重新複製 `zh_keyboard.lua`（或全部 4 個 `.lua` 檔）即可恢復。
- **如何還原成原本的筆畫鍵盤？**  
  將先前備份的 `zh_keyboard.lua.bak` 還原為 `zh_keyboard.lua`，並刪除 `zhuyin_ime.lua`、`zh_zhuyin_data.lua` 與 `zh_zhuyin_data_simp.lua` 後重啟 KOReader 即可。
- **注音符號顯示為方框（豆腐塊）？**  
  請確認 KOReader 的 UI 字體或系統備援字體支援 Unicode 注音符號區塊（`U+3105–U+312F`）與繁簡漢字（例如 Noto Sans CJK）。

## 致謝與授權條款

- 作者：[@lithalpy1010](https://github.com/lithalpy1010)
- `keyboardlayouts/zhuyin_ime.lua` 與鍵盤介面架構修改自 [KOReader](https://github.com/koreader/koreader) 的 `generic_ime.lua` 與 `zh_keyboard.lua`（AGPL-3.0）。
- 字表產生腳本使用 [pypinyin](https://github.com/mozillazg/python-pinyin)（MIT License）取得漢字注音讀音。
- 本專案依循 KOReader 原授權規範，採用 **GNU Affero General Public License v3.0 (AGPL-3.0)** 釋出，詳見 [LICENSE](LICENSE)。
