/**
 * Second Brain LINE Official Account -> GitHub Issues Webhook (Cloudflare Worker)
 * 零外部依賴，可直接貼上 Cloudflare Workers 網頁編輯器部署，或使用 wrangler deploy。
 *
 * 必填環境變數 / Secrets（於 Cloudflare Worker Settings -> Variables and Secrets 設定）：
 *   - LINE_CHANNEL_SECRET       : LINE Messaging API Channel Secret（用於 HMAC-SHA256 簽章驗證）
 *   - LINE_CHANNEL_ACCESS_TOKEN : LINE Messaging API Channel Access Token（用於免費秒回訊息）
 *   - GITHUB_TOKEN              : GitHub Fine-Grained PAT（僅需 xkp88522/second-brain 的 Issues: Read & Write）
 *   - GITHUB_REPO               : 例如 "xkp88522/second-brain"
 *   - ALLOWED_LINE_USER_IDS     : 允許投遞的 LINE userId（多個以逗號分隔；首次可先留空並傳 `/id` 給官方帳號取得）
 *
 * 選填環境變數：
 *   - SITE_URL                  : 例如 "https://xkp88522.github.io/second-brain/"
 *   - INBOX_LABEL               : 預設 "inbox"
 */

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // 健康檢查端點
    if (request.method === "GET") {
      return new Response(
        JSON.stringify({
          ok: true,
          service: "Second Brain LINE Webhook",
          repo: env.GITHUB_REPO || "(not set)",
          whitelist_configured: Boolean((env.ALLOWED_LINE_USER_IDS || "").trim()),
        }),
        { status: 200, headers: { "Content-Type": "application/json; charset=utf-8" } }
      );
    }

    if (request.method !== "POST") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    const rawBody = await request.text();
    const signature = request.headers.get("x-line-signature") || "";

    // 1. 嚴格驗證 LINE HMAC-SHA256 簽章
    if (!env.LINE_CHANNEL_SECRET) {
      return new Response("Missing LINE_CHANNEL_SECRET", { status: 500 });
    }
    const valid = await verifyLineSignature(rawBody, signature, env.LINE_CHANNEL_SECRET);
    if (!valid) {
      return new Response("Invalid LINE signature", { status: 401 });
    }

    let payload;
    try {
      payload = JSON.parse(rawBody);
    } catch {
      return new Response("Bad Request", { status: 400 });
    }

    const events = Array.isArray(payload.events) ? payload.events : [];
    // LINE 後台按「Verify」時會送出空 events，直接回 200 OK
    if (events.length === 0) {
      return new Response("OK", { status: 200 });
    }

    // 使用 waitUntil 確保 LINE Webhook 立即拿到 200 OK 不逾時
    ctx.waitUntil(Promise.all(events.map((ev) => handleEvent(ev, env))));
    return new Response("OK", { status: 200 });
  },
};

async function handleEvent(event, env) {
  if (event.type !== "message" || !event.replyToken) return;

  const userId = event.source?.userId || "";
  const siteUrl = env.SITE_URL || buildDefaultSiteUrl(env.GITHUB_REPO);

  if (event.message?.type !== "text") {
    await replyLine(
      event.replyToken,
      "🧠 目前僅支援文字與連結投遞喔！請直接貼上文章網址或文字摘要傳給我。",
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  const text = (event.message.text || "").trim();
  if (!text) return;

  // 指令：查詢自己的 LINE userId（方便首次設定白名單）
  if (text === "/id" || text.toLowerCase() === "id" || text === "我的ID") {
    await replyLine(
      event.replyToken,
      `你的 LINE User ID：\n${userId}\n\n請將此 ID 填入 Cloudflare Worker 的 ALLOWED_LINE_USER_IDS 與 GitHub Secrets 的 LINE_USER_ID。`,
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  // 指令：快速取得第二大腦網頁連結
  if (text === "/site" || text === "網頁" || text === "看網頁") {
    await replyLine(
      event.replyToken,
      `🧠 第二大腦網頁：\n${siteUrl}`,
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  // 2. 安全白名單檢查（未設定時預設阻擋，防止陌生人加好友後建立公開 Issue）
  const allowedList = (env.ALLOWED_LINE_USER_IDS || "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  if (allowedList.length === 0) {
    await replyLine(
      event.replyToken,
      `⚠️ 尚未設定授權白名單，暫時無法投遞。\n\n你的 LINE User ID：\n${userId}\n\n請先到 Cloudflare Worker 設定 ALLOWED_LINE_USER_IDS 後再試一次！`,
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  if (!allowedList.includes(userId)) {
    await replyLine(
      event.replyToken,
      "🔒 此帳號未授權使用第二大腦投遞功能。",
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  // 3. 建立 GitHub Issue（絕不將 LINE userId 寫入公開 Issue 內文）
  const repo = (env.GITHUB_REPO || "").trim();
  const ghToken = (env.GITHUB_TOKEN || "").trim();
  const inboxLabel = (env.INBOX_LABEL || "inbox").trim();

  if (!repo || !ghToken) {
    await replyLine(
      event.replyToken,
      "⚠️ 系統尚未完成 GITHUB_REPO 或 GITHUB_TOKEN 設定，請檢查 Cloudflare Worker 環境變數。",
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
    return;
  }

  const urls = extractUrls(text);
  const titleSnippet = buildIssueTitle(text, urls);
  const issueBody = [
    urls.length > 0 ? `文章連結：\n${urls.join("\n")}` : "文章連結：",
    "",
    "投遞內容（來自 LINE）：",
    text,
  ].join("\n");

  try {
    const issue = await createGitHubIssue({
      repo,
      token: ghToken,
      title: `[投遞] ${titleSnippet}`,
      body: issueBody,
      labels: [inboxLabel],
    });

    await replyLine(
      event.replyToken,
      `🧠 已收到並建立投遞 #${issue.number}！\n雲端正在聯網查核、整理並更新網頁（約 1 分鐘完成）。\n\n📄 網頁：${siteUrl}`,
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
  } catch (err) {
    await replyLine(
      event.replyToken,
      `❌ 投遞至 GitHub 失敗：${String(err.message || err).slice(0, 180)}`,
      env.LINE_CHANNEL_ACCESS_TOKEN
    );
  }
}

function extractUrls(text) {
  const matches = text.match(/https?:\/\/[^\s<>"'）)」】]+/g);
  return matches ? [...new Set(matches)] : [];
}

function buildIssueTitle(text, urls) {
  const firstLine = text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .find((l) => l && !/^https?:\/\//.test(l));
  const base = firstLine || urls[0] || text;
  const cleaned = base.replace(/\s+/g, " ").trim();
  return cleaned.length > 42 ? `${cleaned.slice(0, 42)}…` : cleaned;
}

function buildDefaultSiteUrl(repo) {
  if (!repo || !repo.includes("/")) return "https://github.com/";
  const [owner, name] = repo.split("/");
  return `https://${owner}.github.io/${name}/`;
}

async function createGitHubIssue({ repo, token, title, body, labels }) {
  const resp = await fetch(`https://api.github.com/repos/${repo}/issues`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
      "User-Agent": "SecondBrain-LINE-Worker/1.0",
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: JSON.stringify({ title, body, labels }),
  });

  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`GitHub HTTP ${resp.status}: ${errText}`);
  }
  return await resp.json();
}

async function replyLine(replyToken, text, accessToken) {
  if (!accessToken || !replyToken) return;
  await fetch("https://api.line.me/v2/bot/message/reply", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      replyToken,
      messages: [{ type: "text", text: text.slice(0, 4900) }],
    }),
  });
}

async function verifyLineSignature(rawBody, signatureHeader, channelSecret) {
  if (!signatureHeader || !channelSecret) return false;
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey(
    "raw",
    enc.encode(channelSecret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sigBuf = await crypto.subtle.sign("HMAC", key, enc.encode(rawBody));
  const computed = arrayBufferToBase64(sigBuf);
  return timingSafeEqual(computed, signatureHeader.trim());
}

function arrayBufferToBase64(buf) {
  const bytes = new Uint8Array(buf);
  let binary = "";
  for (let i = 0; i < bytes.byteLength; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary);
}

function timingSafeEqual(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) {
    diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return diff === 0;
}
