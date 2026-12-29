import assert from "node:assert/strict";
import test from "node:test";
import worker from "./src/index.ts";

const event = { scheduledTime: Date.parse("2026-12-31T21:30:00Z") };
const env = { SYNC_TOKEN: "fake" };
const base = "https://api.github.com/repos/vLLMKR/vllm-docs-kr/actions/workflows/sync-upstream.yml";
const completed = conclusion => ({ status: "completed", conclusion });

function mockGitHub(t, runs, status = 204) {
	return t.mock.method(globalThis, "fetch", async (url, options) => {
		assert.equal(options.headers.Authorization, "Bearer fake");
		if (options.method === "POST") {
			assert.equal(url, base + "/dispatches");
			assert.deepEqual(JSON.parse(options.body), { ref: "main" });
			return new Response(null, { status });
		}
		const request = new URL(url);
		assert.equal(request.origin + request.pathname, base + "/runs");
		assert.equal(request.searchParams.get("branch"), "main");
		assert.equal(request.searchParams.get("created"), ">=2026-12-31T03:17:00Z");
		return Response.json({ workflow_runs: runs });
	});
}

test("dispatch once for a missing or unsuccessful day", async t => {
	for (const runs of [[], [completed("failure"), completed("cancelled")]]) {
		const api = mockGitHub(t, runs);
		await worker.scheduled(event, env);
		assert.equal(api.mock.callCount(), 2);
		api.mock.restore();
	}
});

test("skip success or active runs even after another failure", async t => {
	for (const run of [completed("success"), { status: "queued" }, { status: "in_progress" }]) {
		const api = mockGitHub(t, [completed("failure"), run]);
		await worker.scheduled(event, env);
		assert.equal(api.mock.callCount(), 1);
		api.mock.restore();
	}
});

test("report missing credentials and dispatch errors", async t => {
	const api = mockGitHub(t, [], 403);
	await assert.rejects(worker.scheduled(event, {}), /SYNC_TOKEN/);
	assert.equal(api.mock.callCount(), 0);
	await assert.rejects(worker.scheduled(event, env), /Dispatch failed: 403/);
});

test("never infer a missed run from a failed API query", async t => {
	const api = t.mock.method(globalThis, "fetch", async () => new Response(null, { status: 503 }));
	await assert.rejects(worker.scheduled(event, env), /history failed: 503/);
	assert.equal(api.mock.callCount(), 1);
});

test("check the intended Korean mornings including leap years", async t => {
	const api = t.mock.method(globalThis, "fetch", async () =>
		Response.json({ workflow_runs: [completed("success")] }));
	for (let month = 0; month < 48; month++) {
		const last = new Date(Date.UTC(2027, month + 1, 0)).getUTCDate();
		for (const day of [4, 9, 14, 19, 24, 28, 29, 30, 31]) {
			if (day > last) continue;
			const scheduledTime = Date.UTC(2027, month, day, 21, 30);
			const before = api.mock.callCount();
			await worker.scheduled({ scheduledTime }, env);
			const expected = day === last || day % 5 === 4;
			assert.equal(api.mock.callCount() - before, Number(expected));
		}
	}
});
