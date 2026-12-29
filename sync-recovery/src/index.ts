const workflow = "https://api.github.com/repos/vLLMKR/vllm-docs-kr/actions/workflows/sync-upstream.yml";

type Run = { status: string; conclusion: string | null };

export default {
	async scheduled(event, env) {
		// Cloudflare cannot combine the last day (L) and a list in one trigger.
		const koreanDay = new Date(event.scheduledTime + 9 * 3600_000).getUTCDate();
		if (![1, 5, 10, 15, 20, 25, 30].includes(koreanDay)) return;

		if (!env.SYNC_TOKEN) throw new Error("Missing SYNC_TOKEN");
		const headers = {
			Authorization: `Bearer ${env.SYNC_TOKEN}`,
			"User-Agent": "vllm-kr-sync-recovery",
			Accept: "application/vnd.github+json",
		};
		// At 06:30 KST the UTC date still represents yesterday in Korea.
		const day = new Date(event.scheduledTime).toISOString().slice(0, 10);
		const query = new URLSearchParams({
			branch: "main",
			created: `>=${day}T03:17:00Z`,
			per_page: "10",
		});
		const history = await fetch(`${workflow}/runs?${query}`, { headers });
		if (!history.ok) throw new Error(`Reading sync history failed: ${history.status}`);
		const { workflow_runs } = await history.json<{ workflow_runs: Run[] }>();
		if (workflow_runs.some(run => run.status !== "completed" || run.conclusion === "success")) {
			return;
		}

		const dispatch = await fetch(`${workflow}/dispatches`, {
			method: "POST",
			headers: { ...headers, "Content-Type": "application/json" },
			body: JSON.stringify({ ref: "main" }),
		});
		if (!dispatch.ok) throw new Error(`Dispatch failed: ${dispatch.status}`);
	},
} satisfies ExportedHandler<{ SYNC_TOKEN: string }>;
