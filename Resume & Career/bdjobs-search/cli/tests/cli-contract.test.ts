import { describe, expect, test } from "bun:test";
import { runCLI } from "./helpers";

describe("Bdjobs CLI error contract", () => {
  test("an unknown flag fails with JSON on stderr and never reaches the API", async () => {
    const result = await runCLI(["search", "--query", "supply chain", "--locaton", "Dhaka"]);

    expect(result.exitCode).toBe(1);
    expect(result.stdout).toBe("");
    const error = JSON.parse(result.stderr);
    expect(error.code).toBe("UNKNOWN_FLAG");
    expect(error.error).toContain("--locaton");
  });

  test("detail without an ID fails before making a request", async () => {
    const result = await runCLI(["detail"]);

    expect(result.exitCode).toBe(1);
    expect(result.stdout).toBe("");
    expect(JSON.parse(result.stderr)).toEqual({
      error: "detail requires an <id|url>",
      code: "NO_ID",
    });
  });

  test("an invalid numeric option fails before making a request", async () => {
    const result = await runCLI(["search", "--query", "test", "--page", "not-a-number"]);
    const error = JSON.parse(result.stderr);

    expect(result.exitCode).toBe(1);
    expect(result.stdout).toBe("");
    expect(error.code).toBe("BAD_ARG");
    expect(error.error).toContain("--page");
  });

  test("a fractional --jobage fails instead of truncating to 0", async () => {
    // Number(), not parseInt(): parseInt("0.5") truncates to 0, which would
    // silently drop the postedWithin filter and widen the search.
    const result = await runCLI(["search", "--jobage", "0.5"]);

    expect(result.exitCode).toBe(1);
    expect(JSON.parse(result.stderr).code).toBe("BAD_ARG");
  });

  test("an unknown command fails with JSON on stderr", async () => {
    const result = await runCLI(["frobnicate"]);

    expect(result.exitCode).toBe(1);
    expect(result.stdout).toBe("");
    expect(JSON.parse(result.stderr).code).toBe("BAD_CMD");
  });

  test("detail rejects a foreign URL instead of lifting digits out of it", async () => {
    // A number in an employer ATS link must never fetch whatever bdjobs
    // posting happens to carry that ID.
    const result = await runCLI([
      "detail",
      "https://jobs.smartrecruiters.com/SomeCo/743999123456789-manager",
    ]);

    expect(result.exitCode).toBe(1);
    expect(JSON.parse(result.stderr).code).toBe("BAD_ID");
  });
});
