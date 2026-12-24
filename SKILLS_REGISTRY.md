# 第二大腦跨代理技能總表 (Skills Registry)

> 最後同步時間：2026-12-25 01:57 UTC+08:00（由 `python scripts/sync_skills.py` 自動產生）
> 所有技能皆採用開放 **Agent Skills (`SKILL.md`)** 標準，供 Antigravity、Claude Code、Cursor、Codex 等各類代理直接讀取。

## 同步目標路徑
- 工作區主目錄：`P:\03_內容創作與第二大腦\第二大腦\.agents\skills`
- 跨專案全域同步：`C:\Users\xkp88\.gemini\config\skills`

## 已內化與作業技能清單

| 技能名稱 | 類型 | 觸發與用途說明 | 工作區路徑 |
| :--- | :---: | :--- | :--- |
| `sb-ai-agent-ops-playbook` | 知識內化 | Use this skill when designing, auditing, or rolling out practical AI Agent workflows for solo operators or small teams: prioritizing which business process to automate first, defining an agent's data/blueprint/schedule/reporting spec, implementing Draft-First human-in-the-loop learning loops, or designing model-agnostic shared memory architectures. | [.agents/skills/sb-ai-agent-ops-playbook/SKILL.md](./.agents/skills/sb-ai-agent-ops-playbook/SKILL.md) |
| `sb-ai-content-automation-ops` | 知識內化 | Use this skill when designing, auditing, or executing an AI-driven content generation pipeline (YouTube/Shorts/Social Media) for solo operators, enforcing rule-based iteration, retention-driven optimization, and anti-abuse scheduling. | [.agents/skills/sb-ai-content-automation-ops/SKILL.md](./.agents/skills/sb-ai-content-automation-ops/SKILL.md) |
| `sb-ai-film-production-workflow` | 知識內化 | Use this skill when designing, structuring, or debugging multi-step AI video, short-drama, or visual storytelling pipelines: splitting AI into isolated departments (script, art, storyboard, post, QA) to prevent context rot, locking character turnarounds and scene assets before video generation, and enforcing strict draft-vs-canon version control. | [.agents/skills/sb-ai-film-production-workflow/SKILL.md](./.agents/skills/sb-ai-film-production-workflow/SKILL.md) |
| `sb-find-skills` | 知識內化 | Use this skill when the user asks to find, discover, or install an existing AI agent skill for a task, or asks whether an installable skill exists on skills.sh or GitHub. Enforces leaderboard-first lookup, untrusted-metadata verification, and explicit user confirmation before installing via `npx skills add`. | [.agents/skills/sb-find-skills/SKILL.md](./.agents/skills/sb-find-skills/SKILL.md) |
| `sb-line-ai-cs-design` | 知識內化 | Use this skill when designing, reviewing, or deploying a low-cost LINE Official Account AI customer service bot or Messaging API automation: enforcing strict knowledge-base grounding to prevent hallucinations, implementing human handoff with cooldown windows, minimizing LINE message fees via Reply-First architecture, and adding anti-abuse rate limits. | [.agents/skills/sb-line-ai-cs-design/SKILL.md](./.agents/skills/sb-line-ai-cs-design/SKILL.md) |
| `sb-opensource-ai-tool-eval` | 知識內化 | Use this skill when evaluating, selecting, or adopting open-source and local-first AI tools (stock analysis, browser assistants like Nod, local short-clip editors like SupoClip, local vector search, or AI desktop coworkers): checking BYOK cost control, preview-stage stability risks, and local setup prerequisites. | [.agents/skills/sb-opensource-ai-tool-eval/SKILL.md](./.agents/skills/sb-opensource-ai-tool-eval/SKILL.md) |
| `second-brain-workflow` | 核心作業 | Use this skill to operate the user's Second Brain (第二大腦) workflow in P:\03_內容創作與第二大腦\第二大腦: daily active news collection across 5 domains, processing user-submitted links from GitHub Issues inbox or chat, web fact-checking & practicality analysis, ultra-concise summarization, building & publishing the responsive GitHub Pages website (mobile/desktop), and distilling high-value insights into reusable cross-agent skills. | [.agents/skills/second-brain-workflow/SKILL.md](./.agents/skills/second-brain-workflow/SKILL.md) |
