# 證據來源 (References)

## 本地查核筆記
- [2026-12-22_line-ai-cs-design.md](../../../01_Knowledge/AI_Tech/2026-12-22_line-ai-cs-design.md)（可信度：`A`｜實用度：`High`）
- [2026-12-19_nedctw-free-line-ai-customer-service.md](../../../01_Knowledge/AI_Tech/2026-12-19_nedctw-free-line-ai-customer-service.md)（可信度：`A`｜實用度：`High`）

## 外部權威與一手來源
1. **張耐德（Ned）— 免費自己架 LINE AI 客服機器人（MIT 開源專案 `nedctw/line-ai-cs`）**
   - URL: https://nedc.tw/notes/line-ai-customer-service/
   - 佐證重點：嚴格 `SHOP_INFO` 防幻覺、轉真人推播＋30 分鐘靜默窗口、單用戶 10 分鐘 20 次限流、無資料庫設計。
2. **LINE Messaging API 官方文件**
   - URL: https://developers.line.biz/
   - 佐證重點：Reply Message 免費不計則數，Push Message 計入方案額度，Webhook HMAC-SHA256 簽章驗證規範。
