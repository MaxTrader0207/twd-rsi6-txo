// Cloudflare Worker：準時觸發 GitHub Actions（GitHub 內建排程常延遲數小時）。
// 排程（UTC）在 wrangler.toml：00:02 → daily（台北 08:02）；08:40、11:40 → update（台北 16:40、19:40）。
// 需要 Secret：GH_TOKEN（fine-grained PAT，只給這個 repo 的 Actions: Read and write）。

async function dispatch(env, mode) {
  const url = `https://api.github.com/repos/${env.GH_REPO}/actions/workflows/${env.GH_WORKFLOW}/dispatches`;
  const r = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "twd-rsi6-txo-cron",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ ref: env.GH_REF || "main", inputs: { mode } }),
  });
  if (r.status !== 204) throw new Error(`GitHub dispatch ${mode} 失敗：HTTP ${r.status}`);
  console.log(`dispatched ${mode}`);
}

export default {
  async scheduled(event, env, ctx) {
    const hourUTC = new Date(event.scheduledTime).getUTCHours();
    const mode = hourUTC === 0 ? "daily" : "update";
    let err;
    for (let i = 0; i < 3; i++) {
      try { await dispatch(env, mode); return; } catch (e) { err = e; await new Promise(r => setTimeout(r, 5000)); }
    }
    throw err; // 會出現在 Worker 的 Logs / 失敗統計
  },
  // 只回報狀態，不提供從網址觸發（避免被外人亂打）
  async fetch() {
    return new Response("twd-rsi6-txo-cron ok\n", { headers: { "content-type": "text/plain; charset=utf-8" } });
  },
};
