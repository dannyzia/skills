import { describe, expect, test } from "bun:test";
import { normalizeId } from "../src/commands/detail.js";
import { buildUrl } from "../src/commands/search.js";
import { htmlToText, isoDate, parseSearchRecord } from "../src/helpers.js";

// A real GetJobSearch record shape (fields trimmed to those the parser reads),
// captured live 2026-10-03.
const SAMPLE_RECORD = {
  Jobid: "1540406",
  jobTitle: "Assistant Manager - MIS (Land Documentation)",
  JobTitleBng: null,
  companyName: "Anondo Housing Society",
  location: "Dhaka",
  WorkPlace: "Dhaka",
  publishDate: "2026-10-03T11:49:00Z",
  deadline: "Nov 02, 2026",
  deadlineDB: "2026-11-02T00:00:00Z",
  Salary: "Negotiable",
  Vacancies: "1",
  jobDescription: "<ul><li>First duty</li><li>Second &amp; third duties</li></ul>",
};

describe("search URL building", () => {
  test("maps the portal-skill flags onto bdjobs' parameter names", () => {
    const url = buildUrl({ query: "supply chain", location: "Dhaka", jobage: 14, page: 2 });
    const params = new URL(url).searchParams;

    expect(params.get("isPro")).toBe("1");
    expect(params.get("rpp")).toBe("50");
    expect(params.get("pg")).toBe("2");
    expect(params.get("keyword")).toBe("supply chain");
    expect(params.get("workPlace")).toBe("Dhaka");
    expect(params.get("postedWithin")).toBe("14");
  });

  test("omits filters that were not requested", () => {
    const url = buildUrl({ page: 1 });
    const params = new URL(url).searchParams;

    expect(params.get("keyword")).toBeNull();
    expect(params.get("workPlace")).toBeNull();
    expect(params.get("postedWithin")).toBeNull();
  });
});

describe("search record parsing", () => {
  test("maps the API record onto the portal-skill result shape", () => {
    const card = parseSearchRecord(SAMPLE_RECORD);

    expect(card.id).toBe("1540406");
    expect(card.title).toBe("Assistant Manager - MIS (Land Documentation)");
    expect(card.company).toBe("Anondo Housing Society");
    expect(card.location).toBe("Dhaka");
    expect(card.date).toBe("2026-10-03");
    expect(card.deadline).toBe("2026-11-02");
    expect(card.salary).toBe("Negotiable");
    expect(card.url).toBe("https://bdjobs.com/h/jobs/jobdetails/1540406");
    expect(card.titleBng).toBeNull();
  });

  test("a Bengali title rides along untouched", () => {
    const card = parseSearchRecord({ ...SAMPLE_RECORD, JobTitleBng: "সাপ্লাই চেইন ম্যানেজার" });
    expect(card.titleBng).toBe("সাপ্লাই চেইন ম্যানেজার");
  });

  test("entities in titles and descriptions are decoded", () => {
    const card = parseSearchRecord({ ...SAMPLE_RECORD, jobTitle: "Sales &amp; Marketing" });
    expect(card.title).toBe("Sales & Marketing");
    expect(htmlToText(SAMPLE_RECORD.jobDescription)).toBe(
      "First duty\nSecond & third duties"
    );
  });
});

describe("detail ID normalization", () => {
  test("accepts a bare numeric ID", () => {
    expect(normalizeId("1540406")).toBe("1540406");
  });

  test("accepts the SPA posting URL", () => {
    expect(normalizeId("https://bdjobs.com/h/jobs/jobdetails/1540406")).toBe("1540406");
    expect(normalizeId("bdjobs.com/h/jobs/jobdetails/1540406")).toBe("1540406");
  });

  test("accepts the legacy jobdetails.asp form", () => {
    expect(normalizeId("https://jobs.bdjobs.com/jobdetails.asp?id=1540406")).toBe("1540406");
  });

  test("rejects look-alike hosts and userinfo tricks", () => {
    expect(normalizeId("https://bdjobs.com.evil.io/h/jobs/jobdetails/1540406")).toBeNull();
    expect(normalizeId("https://bdjobs.com@evil.io/h/jobs/jobdetails/1540406")).toBeNull();
  });
});

describe("date handling", () => {
  test("isoDate keeps the date part of ISO datetimes and rejects the rest", () => {
    expect(isoDate("2026-10-03T11:49:00Z")).toBe("2026-10-03");
    expect(isoDate("Nov 02, 2026")).toBeNull();
    expect(isoDate(null)).toBeNull();
    expect(isoDate(42)).toBeNull();
  });
});
