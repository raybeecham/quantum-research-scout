import { describe, expect, it, vi } from "vitest";
import worker, { dispatch, type TriggerEnv } from "../src/index";

const env = {
  REPOSITORY: "owner/repo",
  WORKFLOW_FILE: "hourly-news.yml",
  GITHUB_DISPATCH_TOKEN: "fixture-not-a-token",
} as TriggerEnv;

describe("dispatch", () => {
  it("starts the workflow on main as a cron slot", async () => {
    const fetcher = vi.fn(async () => new Response(null, { status: 204 }));
    await dispatch(env, fetcher as typeof fetch);
    expect(fetcher).toHaveBeenCalledTimes(1);
    const [url, init] = fetcher.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe(
      "https://api.github.com/repos/owner/repo/actions/workflows/hourly-news.yml/dispatches",
    );
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body as string)).toEqual({ ref: "main", inputs: { trigger: "cron" } });
    const headers = init.headers as Record<string, string>;
    expect(headers.Authorization).toBe("Bearer fixture-not-a-token");
    expect(headers["User-Agent"]).toBeTruthy();
  });

  it("fails loudly without echoing the token", async () => {
    const fetcher = vi.fn(async () => new Response('{"message":"Bad credentials"}', { status: 401 }));
    const error = await dispatch(env, fetcher as typeof fetch).catch((e: Error) => e);
    expect(error).toBeInstanceOf(Error);
    expect((error as Error).message).toContain("HTTP 401");
    expect((error as Error).message).not.toContain("fixture-not-a-token");
  });

  it("refuses to run without a token", async () => {
    const fetcher = vi.fn();
    await expect(
      dispatch({ ...env, GITHUB_DISPATCH_TOKEN: undefined }, fetcher as typeof fetch),
    ).rejects.toThrow("GITHUB_DISPATCH_TOKEN is not set");
    expect(fetcher).not.toHaveBeenCalled();
  });
});

describe("workflowFor", () => {
  it("maps every configured cron to its workflow", async () => {
    const { SLOTS, workflowFor } = await import("../src/index");
    const { readFileSync } = await import("node:fs");
    const config = readFileSync(new URL("../wrangler.jsonc", import.meta.url), "utf-8");
    const crons = JSON.parse(config.match(/"crons":\s*(\[[^\]]*\])/)![1]) as string[];
    expect(crons.sort()).toEqual(Object.keys(SLOTS).sort());
    expect(workflowFor("13,43 * * * *", env)).toBe("hourly-news.yml");
    expect(workflowFor("5 0 * * *", env)).toBe("daily-research-scout.yml");
    expect(workflowFor("5 13,14 * * FRI", env)).toBe("weekly-research-synthesis.yml");
  });

  it("refuses an unmapped cron instead of dispatching the wrong workflow", async () => {
    const { workflowFor } = await import("../src/index");
    expect(() => workflowFor("0 * * * *", env)).toThrow("No workflow is mapped");
  });

  it("dispatches the daily briefing as a cron slot", async () => {
    const fetcher = vi.fn(async () => new Response(null, { status: 204 }));
    await dispatch(env, fetcher as typeof fetch, "daily-research-scout.yml");
    const [url, init] = fetcher.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toContain("/actions/workflows/daily-research-scout.yml/dispatches");
    expect(JSON.parse(init.body as string)).toEqual({ ref: "main", inputs: { trigger: "cron" } });
  });
});

describe("Friday scheduled event", () => {
  it("uses Friday in Cloudflare and dispatches weekly synthesis from the Worker handler", async () => {
    const { readFileSync } = await import("node:fs");
    const config = readFileSync(new URL("../wrangler.jsonc", import.meta.url), "utf-8");
    const crons = JSON.parse(config.match(/"crons":\s*(\[[^\]]*\])/)![1]) as string[];
    const cron = crons.find((expression) => expression.startsWith("5 13,14 "));
    // Cloudflare numbers Sunday as 1; require the unambiguous day name.
    expect(cron).toBe("5 13,14 * * FRI");
    const fetcher = vi.fn(async () => new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetcher);
    try {
      await worker.scheduled(
        { cron: cron!, scheduledTime: Date.parse("2026-12-18T14:05:00Z"), noRetry() {} },
        env,
      );
      expect(fetcher).toHaveBeenCalledTimes(1);
      expect(fetcher).toHaveBeenCalledWith(
        "https://api.github.com/repos/owner/repo/actions/workflows/weekly-research-synthesis.yml/dispatches",
        expect.objectContaining({
          method: "POST",
          body: JSON.stringify({ ref: "main", inputs: { trigger: "cron" } }),
        }),
      );
    } finally {
      vi.unstubAllGlobals();
    }
  });
});
