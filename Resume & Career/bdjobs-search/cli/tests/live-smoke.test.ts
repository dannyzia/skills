import { expect, test } from "bun:test";
import { parseJSON, runCLI } from "./helpers";

// Live smoke test against bdjobs' real endpoints — the add-portal.md contract
// requires a portal CLI to prove itself against live data before it is
// registered. Three requests total, kept low per the personal-use warning.

interface SearchJson {
  meta: { count: number; page: number; total: number | null };
  results: {
    id: string;
    title: string | null;
    company: string | null;
    url: string;
    date: string | null;
  }[];
}

test("live search returns real, complete results", async () => {
  const result = await runCLI([
    "search",
    "-q",
    "supply chain",
    "-l",
    "Dhaka",
    "--jobage",
    "30",
    "--limit",
    "5",
    "--format",
    "json",
  ]);

  expect(result.exitCode).toBe(0);
  expect(result.stderr).toBe("");
  const json = parseJSON<SearchJson>(result);

  expect(json.meta.page).toBe(1);
  expect(json.meta.count).toBeGreaterThan(0);
  expect(json.results.length).toBeGreaterThan(0);

  for (const r of json.results) {
    expect(r.id).not.toBeNull();
    expect(r.id).not.toBe("");
    expect(r.title).not.toBeNull();
    expect(r.title).not.toBe("");
    expect(r.url).toMatch(/bdjobs\.com\/h\/jobs\/jobdetails\/\d+$/);
  }
});

test("live detail returns a parsed posting (or the documented not-found shape)", async () => {
  const search = parseJSON<SearchJson>(
    await runCLI([
      "search",
      "-q",
      "supply chain",
      "-l",
      "Dhaka",
      "--limit",
      "1",
      "--format",
      "json",
    ])
  );
  const id = search.results[0].id;

  const result = await runCLI(["detail", id, "--format", "json"]);
  expect(result.exitCode).toBe(0);
  const detail = JSON.parse(result.stdout) as {
    id: string;
    title: string | null;
    found?: boolean;
    note?: string;
  };

  expect(detail.id).toBe(id);
  // Either the subsystem knows the posting (parsed fields populated) or it
  // legitimately lags (found: false + note) — both are valid exit-0 outcomes.
  if (detail.found) {
    expect(detail.title).not.toBeNull();
  } else {
    expect(detail.note).toBeTruthy();
  }
});
