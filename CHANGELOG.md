# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-12

### Added
- Standard Dachen (大千) Zhuyin (Bopomofo) keyboard layout (`keyboardlayouts/zh_keyboard.lua`) replacing KOReader's stock `zh_keyboard.lua`.
- Dedicated Zhuyin IME engine (`keyboardlayouts/zhuyin_ime.lua`) based on KOReader's `generic_ime.lua` with top candidate bar support (`getBarCandidates`, `selectCandidate`), staged symbol display (`stageChar`), and auto-finalization (`finalizePending`).
- One-tap Traditional / Simplified Chinese output switching (`簡` / `繁` toggle key) within the same keyboard interface.
- Pre-built Traditional Chinese table (`keyboardlayouts/zh_zhuyin_data.lua`, Big5, 13,051 characters / 1,478 syllable codes) and Simplified Chinese table (`keyboardlayouts/zh_zhuyin_data_simp.lua`, GB2312, 6,763 characters / 1,401 syllable codes).
- Python dictionary builder (`scripts/build_zhuyin_data.py`) supporting `--split`, `--charset`, `--freq`, `--starter`, and custom Taiwan reading overrides (`EXTRA`).

[1.0.0]: https://github.com/lithalpy1010/koreader-zhuyin/releases/tag/v1.0.0
