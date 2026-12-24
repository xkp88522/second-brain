---
title: "CleanYourTV：透過 Wi-Fi ADB 一鍵淨化 Android/Google TV 廣告與臃腫軟體"
date: 2026-12-24
domain: "Productivity"
source_type: "passive-line"
source_url: "https://github.com/Gathin23/cleanyourtv/blob/main/README.zh-TW.md"
source_name: "GitHub (Gathin23/cleanyourtv)"
credibility: "A"
practicality: "High"
tags: ["AndroidTV", "GoogleTV", "開源工具", "去廣告", "ADB"]
distilled_to_skill: "sb-opensource-ai-tool-eval"
---

# CleanYourTV：透過 Wi-Fi ADB 一鍵淨化 Android/Google TV 廣告與臃腫軟體

## 極簡結論（30～80 字）
> 經核實為高人氣 Python 開源工具（6.6 萬+ Stars），可透過 Wi-Fi ADB 移除 Android/Google TV 廣告與追蹤程式並換裝極簡桌面；採停用而非硬刪，支援可逆復原。

## 核心重點（最多 3 點）
- **重點 1（免 Root Wi-Fi ADB 淨化）**：不需刷機或實體線連接，透過區域網路 ADB 停用智慧電視預載的廣告推薦列、追蹤服務與臃腫軟體（Bloatware）。
- **重點 2（極簡桌面替換）**：可將雜亂的原生首頁替換為類似 Apple TV 風格的乾淨桌面（亦有社群衍生手機控制端 `cleanyourtv-app`），提升電視流暢度與視覺體驗。
- **重點 3（可逆與授權檢核）**：採用停用（Disable）而非永久刪除系統分區檔案，降低變磚風險；惟 GitHub 中繼資料授權顯示 `NOASSERTION`，導入或二開前應先檢視腳本內容與授權聲明。

## 真實性與實用性查核
- **可信度評級**：`A` — 一手 GitHub 倉庫（`Gathin23/cleanyourtv`）擁有 66,345 Stars 與繁體中文說明文件，並獲技術媒體與開發者社群廣泛討論與驗證。
- **交叉比對來源**：
  1. [GitHub - Gathin23/cleanyourtv](https://github.com/Gathin23/cleanyourtv) — 證實 Python 實作、Wi-Fi ADB 原理、繁中文件與 Apple TV 風格桌面功能。
  2. [YouTube / 技術評測介紹](https://cleanyour.tv/) — 印證其非破壞性停用系統套件與移除首頁廣告列的實測效果。
- **潛在偏誤或限制**：部分電視品牌（如特定客製 ROM）可能將系統服務與遙控器／輸入源綁定，執行前仍應確認停用清單並保留還原指令；且 `NOASSERTION` 授權不適合直接打包商用。
- **實用性評估**：`High` — 適合有 Android TV / Google TV 裝置的使用者立即改善卡頓與首頁廣告問題；其「非破壞性可逆停用」設計亦是系統自動化腳本的良好範本。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：執行任何系統清理／ADB 自動化腳本前，必須確認「授權標示是否明確（避開不明授權商用）」與「是否採可逆停用（Reversible Disable）機制」。
- **對應技能**：[sb-opensource-ai-tool-eval](../../.agents/skills/sb-opensource-ai-tool-eval/SKILL.md)
