# 每日財經情報總匯 · Web Story Hub (PWA)

零外部 CDN 依賴的 GitHub Pages 可安裝 PWA（同時支援瀏覽器網站、iPhone / Android 主畫面安裝、以及 Mac / Windows 桌面安裝與離線快取閱讀）。

**正式網址：** https://siuhim08.github.io/daily-financial-hub/

## 檔案架構

- `index.html` — Draft B 介面主體（零外部 CDN、支援電腦三欄／手機單欄、日夜模式、`A-/A/A+` 調字、頁內雙語全文直讀、未來 7 日累積追蹤清單、Gemini Neon 研究專題、COT 極端倉位進度條與可搜尋篩選影響矩陣）
- `manifest.webmanifest` — PWA Web App Manifest（standalone 獨立視窗、捷徑、`any` 與 `maskable` 圖示）
- `sw.js` — Service Worker（App Shell 離線快取 + `data/latest.json` Network-First 即時更新）
- `icons/` — 高解析 PNG 圖示（`icon-192.png`、`icon-512.png`、`icon-maskable-512.png`、`apple-touch-icon.png`）
- `data/latest.json` — 每日 09:00 HKT 排程自動更新的結構化情報資料檔
- `scripts/validate_latest.py` — 零依賴 Python 3 驗證器與 Google Drive `7-Day Watchlist Ledger.json` 自動同步／過期清除工具

## 安裝方式

- **iPhone / iPad (Safari)：** 開啟網址 → 點擊底部「分享」→「加入主畫面」。
- **Android (Chrome)：** 開啟網址 → 點擊頁頂「📲 安裝 App」或選單「安裝應用程式」。
- **Mac / Windows (Chrome / Edge / macOS Safari)：** 點擊頁頂「📲 安裝 App」、網址列右側安裝圖示，或 Safari「檔案 → 加入 Dock」。

## 每日 09:00 HKT 排程自動更新

驗證並同步最新 Watchlist 帳本後推送：

```bash
python3 scripts/validate_latest.py data/latest.json --watchlist /tmp/watchlist.json --run-date "$(TZ=Asia/Hong_Kong date +%F)"
git add data/latest.json
git commit -m "chore(daily): update briefing data $(TZ=Asia/Hong_Kong date +%F)"
git push origin main
```
