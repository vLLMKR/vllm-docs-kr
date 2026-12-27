import { bindings, defineConfig, triggers } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig({
	worker: {
		name: "vllm-kr-sync-recovery",
		compatibilityDate: "2026-10-23",
		entrypoint,
		workersDev: false,
		previewUrls: false,
		limits: { cpuMs: 10 },
		observability: { enabled: false },
		env: { SYNC_TOKEN: bindings.secret() },
		triggers: [triggers.scheduled({ schedule: "30 21 4,9,14,19,24,28-31 * *" })], // 06:30 KST the following day
	},
});
