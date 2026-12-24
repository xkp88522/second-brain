---
name: sb-opensource-ai-tool-eval
description: >-
  Use this skill when evaluating, selecting, or adopting open-source and local-first
  AI tools (stock analysis, browser assistants like Nod, local short-clip editors
  like SupoClip, local vector search, or AI desktop coworkers): checking BYOK cost
  control, preview-stage stability risks, and local setup prerequisites.
---

# 開源與本地端 AI 工具選型與導入評估法 (Open-Source AI Tool Evaluation)

> 來源：由第二大腦查核高可信度（B）且高實用性（High）GitHub 開源 AI 工具實務整理後內化。
> 最後更新：2026-12-22

## 適用情境 (When to Use)
- 評估以 GitHub 開源工具取代高月費 SaaS（如股票 AI 分析、長片轉直式短片、瀏覽器重複任務助理、本地筆記向量檢索）。
- 規劃「免軟體授權費＋自備 API Key（BYOK）」的低成本個人生產力工具鏈。
- 審查標榜「免費開源」的早期 AI 專案是否適合導入正式工作流。

## 核心原則 / 決策框架

### 1. BYOK 成本與隱私優先（Bring Your Own Key & Local-First）
- 優先選擇支援自備 API Key（BYOK）與本地端資料處理（如本地向量檢索、本地剪輯）的開源專案，避免訂閱費鎖定與敏感資料外流。

### 2. 成熟度與 Preview 風險分級
- 導入前必查專案狀態（Stars 趨勢、近期 Commit 頻率、是否標註 `Preview` / 測試版），將早期工具限縮在可容錯的輔助場景，避免直接掛載於不可逆的核心業務。

### 3. 技術門檻與維運成本評估
- 「免軟體費」不等於「零成本」：須明確盤點環境前置條件（GitHub/CLI 操作、依賴安裝、API Key 申請與配額控管），確認維護時間低於手動作業成本。

### 4. 免費雲端算力／Colab 輔助工具的佇列與條款檢核
- 針對掛載於 Google Colab 等免費／限額 GPU 環境的開源輔助工具（如 `h3-colab-queue` 佇列管理與 VM 防斷線守衛），應評估其是否具備 **單任務排隊防 OOM 崩潰**、**斷線／逾時保護** 與 **本地狀態監控**。
- 導入前須核對雲端平台的服務條款（ToS）與防閒置政策，避免因自動保活腳本觸發帳號或 GPU 配額限制，且不可將其視為無上限正式生產伺服器。

## 操作檢查清單 (Checklist)
- [ ] 已確認專案開源授權條款（個人／商用授權限制，例如免費僅限個人創作者）。
- [ ] 已評估專案是否處於 Preview 階段，並備有資料備份或替代方案。
- [ ] 已設定自備 API Key 的費用上限（Budget Alert / Rate Limit）。
- [ ] 已盤點主要替代工具類別（如瀏覽器自動化 `Nod`、開源短片剪輯 `SupoClip`、本地向量檢索、AI 桌面助理等）是否真正契合現有瓶頸。
- [ ] 若為 Google Colab / 雲端 GPU 輔助腳本，已確認具佇列防 OOM 機制且符合平台 ToS 與配額限制。

## 常見陷阱與反模式 (Anti-Patterns)
- **只看 Star 數與「免費」就全面替換現有流程**：忽略 Preview 專案的 API 變動與維護成本，導致工作流中斷。
- **未設 API 額度上限**：本地自動化腳本或股票推播工具若出現迴圈錯誤，可能瞬間燒光 BYOK 額度。

### 增量補充（2026-12-22：利用 Claude 桌面版快速安裝 AI Skills 與 5 個實用工具解析）
- 環境預檢：確認本機是否具備 Node.js 18+ 或 Python 環境，並交由 Claude 協助安裝缺少的相依套件。
- 分流應用：依據需求選擇對應的 Skill（如架構圖、簡報設計、回答精簡化或創意發想），避免過度消耗用量。
- 反覆優化：啟用監控機制（如 task-observer），根據日常修正行為持續校準 Skill 的運作原則。
- **補充檢查點**：
  - [ ] 確認 Claude 桌面版方案與 Code 分頁存取權限
  - [ ] 提供正確的 GitHub 技能儲存庫網址給 Claude
  - [ ] 檢查本機執行環境（Node.js / Python）是否齊全
  - [ ] 驗證工具輸出結果是否符合預期規範
- **補充避坑提醒**：
  - 陷阱：在免費版網頁版 Claude 嘗試使用需要 Code 分頁與本地環境支援的 Skills 安裝指令。
  - 替代做法：升級至 Pro 方案並使用桌面版，或改用手動配置設定檔的方式部署。

### 增量補充（2026-12-24：本地推論／語音／系統腳本授權與閉源套件對照）
- **授權條款精細分級**：除區分個人／商用外，須明確檢查 `AGPL-3.0`（修改後對外提供網路服務具開源傳染性，如 `VoiceStudio`）與 `NOASSERTION`（授權不明，僅限個人檢視原始碼後自用，如 `cleanyourtv`），商用優先選 `Apache-2.0` / `MIT`（如 `Magnitude`）。
- **本地資源分層與協議整合**：評估本地 AI 引擎時，優先檢查是否支援 **GPU/RAM/SSD 分層卸載**（突破 VRAM 上限）及是否提供 **本地 API / MCP** 介面以取代高月費雲端 SaaS。
- **系統清理腳本可逆原則**：涉及 ADB 或系統設定修改的開源工具，僅採用「非破壞性停用（Reversible Disable）」且附帶還原指令的方案。
- **閉源商業 AI 套件對照**：面對 All-in-One 閉源 AI 辦公軟體（如 `AI Office Studio`），先核對機密資料留存邊界與訂閱鎖定風險，非必要不取代可控的本地端／BYOK 工作流。

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
