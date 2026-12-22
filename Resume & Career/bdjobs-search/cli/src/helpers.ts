// Data source: bdjobs.com's own JSON APIs on gateway.bdjobs.com (the same
// endpoints the bdjobs Angular SPA calls). No authentication required.
// Both endpoints return JSON, so there is no HTML card parsing here — only
// HTML cleanup, because descriptions arrive as markup (<ul><li>...).

export const SEARCH_URL =
  "https://gateway.bdjobs.com/recruitment-account-test/api/JobSearch/GetJobSearch"
export const DETAIL_URL =
  "https://gateway.bdjobs.com/ActtivejobsTest/api/JobSubsystem/jobDetails"
// Public posting page a human opens for a job ID (the legacy
// jobs.bdjobs.com/jobdetails.asp?id=<id> redirects here).
export const JOB_URL_BASE = "https://bdjobs.com/h/jobs/jobdetails"

export const RPP = 50 // bdjobs' own SPA page size; rpp > 50 is not honored

export function writeError(error: string, code: string): void {
  process.stderr.write(JSON.stringify({ error, code }) + "\n")
}

const UA = "Mozilla/5.0 (compatible; bdjobs-search-cli/1.0)"

/** Fetch JSON with exponential backoff on 429/5xx. Returns null on a 404. */
export async function jsonFetch(url: string): Promise<unknown | null> {
  const maxRetries = 6
  let delay = 500
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    const response = await fetch(url, {
      headers: {
        "User-Agent": UA,
        Accept: "application/json",
      },
      redirect: "follow",
      signal: AbortSignal.timeout(20000),
    })
    if (response.status === 429 || response.status >= 500) {
      if (attempt === maxRetries) {
        throw new Error(`Request failed: ${response.status} ${response.statusText}`)
      }
      const jitter = Math.floor(Math.random() * 500)
      await new Promise((r) => setTimeout(r, delay + jitter))
      delay = Math.min(delay * 2, 8000)
      continue
    }
    if (response.status === 404) return null
    if (!response.ok) {
      throw new Error(`Request failed: ${response.status} ${response.statusText}`)
    }
    return response.json()
  }
  throw new Error("Request failed after max retries")
}

export interface JobCard {
  id: string
  // string on search records (bdjobs always fills jobTitle), null on detail
  // records when the subsystem returns a sparse entry.
  title: string | null
  company: string | null
  location: string | null
  date: string | null // publishDate, ISO date (YYYY-MM-DD)
  url: string
  deadline: string | null
  salary: string | null
  vacancies: string | null
  titleBng: string | null // Bengali job title, when the posting has one
}

export interface JobDetail extends JobCard {
  postedOn: string | null
  description: string | null
  jobContext: string | null
  education: string | null
  experience: string | null
  skills: string | null
  additionalRequirements: string | null
  benefits: string | null
  jobNature: string | null
  companyBusiness: string | null
  companyAddress: string | null
  companyWeb: string | null
  applyInstruction: string | null
  applyEmail: string | null
  applyUrl: string | null
  /** true only when the detail subsystem confirmed the posting; undefined when unknown */
  found?: boolean
  /** set when the detail subsystem does not know this ID yet (fresh/expired posting) */
  note?: string
}

/**
 * Convert a Unicode code point to a string. Uses `fromCodePoint` (not
 * `fromCharCode`) so supplementary-plane code points (e.g. emoji, U+1F600)
 * decode correctly, and drops out-of-range values instead of throwing.
 */
function numericEntity(cp: number): string {
  return cp >= 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : ""
}

export function decodeHtmlEntities(text: string): string {
  return text
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&apos;/g, "'")
    .replace(/&#(\d+);/g, (_, dec) => numericEntity(parseInt(dec, 10)))
    .replace(/&#[xX]([0-9a-fA-F]+);/g, (_, hex) => numericEntity(parseInt(hex, 16)))
    .replace(/&nbsp;/g, " ")
}

function stripTags(html: string): string {
  return html.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim()
}

/** Single-line text: entities decoded, tags stripped, whitespace collapsed. */
export function clean(html: string | null | undefined): string | null {
  if (!html) return null
  return decodeHtmlEntities(stripTags(String(html))) || null
}

/**
 * Multi-line text for descriptions: <br> and block-level closing tags become
 * newlines so paragraph and bullet structure survives (bdjobs descriptions
 * are <ul><li> lists more often than paragraphs).
 */
export function htmlToText(html: string | null | undefined): string | null {
  if (!html) return null
  const withBreaks = String(html)
    .replace(/<\s*br\s*\/?>/gi, "\n")
    .replace(/<\/(p|li|ul|ol|div|h\d|tr)>/gi, "\n")
  const text = decodeHtmlEntities(withBreaks.replace(/<[^>]+>/g, " "))
    // Collapse horizontal whitespace only — [^\S\n] is "whitespace except
    // newline" — because the newlines above ARE the paragraph structure
    // this function exists to preserve.
    .replace(/[^\S\n]+/g, " ")
    .replace(/ *\n */g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim()
  return text || null
}

/** "2026-10-03T11:49:00Z" -> "2026-10-03"; anything else -> null. */
export function isoDate(value: unknown): string | null {
  if (typeof value !== "string") return null
  const m = value.match(/^(\d{4}-\d{2}-\d{2})/)
  return m ? m[1] : null
}

function str(rec: Record<string, unknown>, key: string): string | null {
  const v = rec[key]
  if (v === null || v === undefined) return null
  const s = String(v).trim()
  return s === "" ? null : s
}

/** Map one GetJobSearch `data[]` record to the portal-skill JobCard shape. */
export function parseSearchRecord(rec: Record<string, unknown>): JobCard {
  const id = str(rec, "Jobid") ?? ""
  return {
    id,
    title: clean(rec["jobTitle"] as string) ?? "(untitled)",
    company: clean(rec["companyName"] as string),
    location: clean(rec["location"] as string) ?? clean(rec["WorkPlace"] as string),
    date: isoDate(rec["publishDate"]),
    url: id ? `${JOB_URL_BASE}/${id}` : "",
    deadline: isoDate(rec["deadlineDB"]) ?? clean(rec["deadline"] as string),
    salary: clean(rec["Salary"] as string),
    vacancies: str(rec, "Vacancies"),
    titleBng: clean(rec["JobTitleBng"] as string),
  }
}
