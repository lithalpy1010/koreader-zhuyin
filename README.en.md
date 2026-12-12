# KOReader Zhuyin (Bopomofo) Keyboard — Traditional & Simplified Chinese

[![KOReader](https://img.shields.io/badge/KOReader-Keyboard%20Layout-blue)](https://github.com/koreader/koreader)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

[繁體中文說明](README.md)

> [!IMPORTANT]
> This layout replaces KOReader's stock `zh_keyboard.lua`. Always back up the original file first. Currently tested only on the **2022 Kindle Scribe**; it should also work on other devices where `koreader/frontend/` is user-accessible (other Kindle models, Kobo, PocketBook, Linux desktop, etc.) — feedback from other devices is welcome!

A **Dachen (大千) Zhuyin / Bopomofo** virtual keyboard layout for [KOReader](https://github.com/koreader/koreader) that replaces the stock stroke-based Chinese keyboard (`zh_keyboard.lua`), featuring an interactive candidate bar and **instant one-tap switching between Traditional and Simplified Chinese output** within the same input interface.

<p align="center">
  <img src="docs/demo.jpg" alt="KOReader Zhuyin Keyboard Demo showing Traditional and Simplified input (頭號头号)" width="460">
</p>

## Features

- **Standard Dachen (大千) Layout**: All 41 Bopomofo symbols and tone marks are accessible directly on the main keyboard layer.
- **One-Tap Traditional / Simplified Toggle**: Use the same Zhuyin input workflow while switching between Traditional (Big5, ~13,051 chars / 1,478 codes) and Simplified (GB2312, ~6,763 chars / 1,401 codes) tables via the `簡` / `繁` key.
- **10-Slot Candidate Bar**: Displays matching candidates across the top row with `‹` / `›` pagination (up to 300 candidates per syllable).
- **Flexible Neutral Tone Input**: Neutral tone (`˙`) is accepted either before or after the syllable.
- **Non-Intrusive Engine**: Ships a dedicated `zhuyin_ime.lua` extending KOReader's `generic_ime.lua`, leaving the stock `generic_ime.lua` completely untouched.
- **Customizable Dictionary Builder**: Includes `scripts/build_zhuyin_data.py` to rebuild tables with custom frequency lists or Taiwan pronunciation overrides.

## Keyboard Layout

```text
[‹] Cand1 Cand2 Cand3 Cand4 Cand5 Cand6 Cand7 Cand8 Cand9 Cand10 [›]
 ㄅ  ㄉ  ˇ   ˋ   ㄓ  ˊ   ˙   ㄚ  ㄞ  ㄢ  ㄦ  ⌫
 ㄆ  ㄊ  ㄍ  ㄐ  ㄔ  ㄗ  ㄧ  ㄛ  ㄟ  ㄣ  ←   →
 ㄇ  ㄋ  ㄎ  ㄑ  ㄕ  ㄘ  ㄨ  ㄜ  ㄠ  ㄤ  [ 清除 ]
 ㄈ  ㄌ  ㄏ  ㄒ  ㄖ  ㄙ  ㄩ  ㄝ  ㄡ  ㄥ  ，  。
123 🌐  簡   [         空格         ]  ？  ！  ↵
```

## Installation

> [!IMPORTANT]
> This layout replaces KOReader's stock `zh_keyboard.lua`. Always back up the original file first. Tested on **Kindle**, and compatible with devices where `koreader/frontend/` is user-accessible (Kindle, Kobo, PocketBook, Linux desktop, etc.).

1. **Download** the latest `koreader-zhuyin-v*.zip` from [Releases](https://github.com/lithalpy1010/koreader-zhuyin/releases) (or click **`<> Code` → `Download ZIP`** on the repository homepage and extract the `keyboardlayouts/` folder).
2. **Back up** your existing `zh_keyboard.lua` in KOReader's keyboard layout directory:
   - **Kindle**: `koreader/frontend/ui/data/keyboardlayouts/` (`/mnt/us/koreader/frontend/ui/data/keyboardlayouts/`)
   - **Kobo**: `.adds/koreader/frontend/ui/data/keyboardlayouts/`
   - **PocketBook**: `applications/koreader/frontend/ui/data/keyboardlayouts/`
   - **Linux / Desktop**: `<koreader_dir>/frontend/ui/data/keyboardlayouts/`
3. **Copy all 4 Lua files** from `keyboardlayouts/` into that directory:
   - `zh_keyboard.lua`
   - `zhuyin_ime.lua`
   - `zh_zhuyin_data.lua`
   - `zh_zhuyin_data_simp.lua` *(optional; without it, the toggle stays in Traditional mode)*
4. **Restart KOReader** and switch to the Chinese keyboard using the globe key (`🌐`).

## Usage

- **Traditional / Simplified Toggle**: Opens in Traditional Chinese mode by default (toggle key shows `簡`). Tap `簡` to switch to Simplified Chinese mode (key highlights and displays `繁`).
- **Typing & Selection**: Type a Bopomofo syllable (e.g., `ㄑㄧˊ`). The pending symbols appear in the text field while matching characters populate the top candidate bar. Tap a candidate to commit it, or use `‹` / `›` to browse pages.
- **First Tone & Quick Commit**: Press `空格` (Space) to commit the top candidate — first-tone syllables require no tone mark.
- **Clear & Backspace**: Tap `清除` to discard the current pending Zhuyin input; tap `⌫` to delete one symbol at a time.
- **Continuous Syllables**: Starting a new syllable without selecting a candidate automatically commits the top candidate of the previous syllable.

## Rebuilding the Character Tables (Optional)

Pre-built tables are included in `keyboardlayouts/`. To customize frequency order or readings on your computer:

```bash
python3 -m pip install -r scripts/requirements.txt
python3 scripts/build_zhuyin_data.py --split --outdir keyboardlayouts
```

Additional options:
- `--freq <path>`: Custom character frequency file (most frequent characters first).
- `--charset big5|gb2312|both`: Generate a single combined or script-specific table.
- `--starter`: Build tiny starter tables without installing `pypinyin`.
- Edit the `EXTRA` dictionary in `scripts/build_zhuyin_data.py` to override specific pronunciations.

## Notes & Troubleshooting

- **After KOReader updates**: Updating KOReader overwrites `zh_keyboard.lua`. Simply re-copy the files in `keyboardlayouts/` afterward.
- **Uninstall**: Restore your backed-up `zh_keyboard.lua` and remove `zhuyin_ime.lua`, `zh_zhuyin_data.lua`, and `zh_zhuyin_data_simp.lua`.

## Credits & License

- Author: [@lithalpy1010](https://github.com/lithalpy1010)
- `keyboardlayouts/zhuyin_ime.lua` and `keyboardlayouts/zh_keyboard.lua` are derived from [KOReader](https://github.com/koreader/koreader)'s `generic_ime.lua` and `zh_keyboard.lua` (AGPL-3.0).
- Dictionary generation uses [pypinyin](https://github.com/mozillazg/python-pinyin) (MIT).
- Released under the **GNU Affero General Public License v3.0 (AGPL-3.0)**. See [LICENSE](LICENSE) for details.
