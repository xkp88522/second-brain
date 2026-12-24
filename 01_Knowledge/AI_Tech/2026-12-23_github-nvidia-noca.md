---
title: "NVIDIA/NOCA：將代理運行時與主機控制隔離的開源電腦操作代理"
date: 2026-12-23
domain: "AI_Tech"
source_type: "active-daily"
source_url: "https://github.com/NVIDIA/NOCA"
source_name: "GitHub (NVIDIA/NOCA)"
credibility: "S"
practicality: "High"
tags: [NVIDIA, ComputerUse, AI-Agent, 沙盒安全, Apache-2.0]
distilled_to_skill: "none"
---

# NVIDIA/NOCA：將代理運行時與主機控制隔離的開源電腦操作代理

## 極簡結論（30～80 字）
> NVIDIA 官方開源（Apache-2.0，9,442 Stars），將 Agent 運行於 OpenShell 沙盒並與桌面/瀏覽器/終端機控制器隔離，以外部安全策略與畫面狀態驗證降低電腦操作代理的誤操作風險。

## 核心重點（最多 3 點）
- **重點 1（執行期與目標機雙層隔離）**：Agent 本體在 NVIDIA OpenShell 沙盒中推論，透過受控介面驅動隔離目標機上的桌面、瀏覽器與終端機，避免模型直接取得主機最高權限。
- **重點 2（外部防禦鎖定與狀態驗證）**：安全策略、工具核准與點擊前畫面狀態變化驗證皆在模型外部強制執行，實踐高風險動作的架構級防呆。
- **重點 3（Apache-2.0 商用友善）**：具備 CLI 與完整研究工具鏈，適合評估或借鏡至需要自動化操控瀏覽器與桌面環境的 AI 工作流。

## 真實性與實用性查核
- **可信度評級**：`S` — NVIDIA 官方 GitHub 組織發布，具備 9,442 Stars（單日 +2,518）與明確 Apache-2.0 授權。
- **交叉比對來源**：
  1. [GitHub - NVIDIA/NOCA](https://github.com/NVIDIA/NOCA) — 官方開源倉庫與架構文件
  2. [NVIDIA / 技術解析報導](https://www.nvidia.com/) — 確認 OpenShell 沙盒隔離與外部策略驗證設計
- **潛在偏誤或限制**：定位為實驗性研究工具與 Harness，跨平台桌面自動化仍依賴隔離目標機環境配置。
- **實用性評估**：`High` — 可直接用於設計或強化 AI Agent 的安全沙盒架構與電腦操作驗證流程。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：高權限電腦操作代理應採「沙盒推論＋目標機隔離＋外部狀態驗證」架構，後續可評估併入 `sb-ai-agent-ops-playbook` 或 `sb-opensource-ai-tool-eval`。
- **對應技能**：`無`
