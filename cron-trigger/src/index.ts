/* Starts Frontier Signal workflows from Cloudflare's scheduler. GitHub can drop or
   badly delay its own scheduled events, so each Worker cron dispatches the matching
   workflow with trigger=cron, which that workflow's due gate treats exactly like a
   scheduled slot. A slot already covered by GitHub's own schedule is skipped there. */

export type TriggerEnv = Env & { GITHUB_DISPATCH_TOKEN?: string };

// Keep these expressions identical to wrangler.jsonc "triggers.crons".
export const SLOTS: Readonly<Record<string, string>> = {
  // Hourly news: the same minutes as hourly-news.yml.
  "13,43 * * * *": "hourly-news.yml",
  // Daily briefing: 6 PM CST / 7 PM CDT, the workflow's primary UTC-midnight slot.
  "5 0 * * *": "daily-research-scout.yml",
  // Weekly synthesis: 8:05 AM Central on Fridays in either CDT (13:05 UTC) or
  // CST (14:05 UTC); the slot before the 8 AM cutoff skips as already published.
  "5 13,14 * * FRI": "weekly-research-synthesis.yml",
};

export function workflowFor(cron: string, env: TriggerEnv): string {
  const workflow = SLOTS[cron];
  if (!workflow) throw new Error(`No workflow is mapped to cron "${cron}"`);
  // WORKFLOW_FILE remains the hourly workflow's name for existing deployments.
  return workflow === "hourly-news.yml" && env.WORKFLOW_FILE ? env.WORKFLOW_FILE : workflow;
}

export async function dispatch(
  env: TriggerEnv,
  fetcher: typeof fetch = fetch,
  workflow: string = env.WORKFLOW_FILE,
): Promise<void> {
  if (!env.GITHUB_DISPATCH_TOKEN) throw new Error("GITHUB_DISPATCH_TOKEN is not set");
  const url = `https://api.github.com/repos/${env.REPOSITORY}/actions/workflows/${workflow}/dispatches`;
  const response = await fetcher(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GITHUB_DISPATCH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "frontier-hourly-trigger",
    },
    body: JSON.stringify({ ref: "main", inputs: { trigger: "cron" } }),
  });
  if (!response.ok) {
    // GitHub's message (expired token, unknown input) is safe to log; it never echoes the token.
    const detail = (await response.text()).slice(0, 300);
    throw new Error(`GitHub dispatch failed for ${workflow}: HTTP ${response.status} ${detail}`);
  }
}

export default {
  async scheduled(controller, env) {
    // A thrown error marks the cron invocation as failed in Workers logs.
    await dispatch(env, fetch, workflowFor(controller.cron, env));
  },
} satisfies ExportedHandler<TriggerEnv>;
