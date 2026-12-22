import {
  DETAIL_URL,
  JOB_URL_BASE,
  jsonFetch,
  clean,
  htmlToText,
  isoDate,
  writeError,
  type JobDetail,
} from "../helpers.js"

export interface DetailOpts {
  id: string
  format: "json" | "plain"
}

const BDJOBS_HOST = /(^|\.)bdjobs\.com$/i

/**
 * Accept a raw job ID or a bdjobs.com posting URL — the SPA form
 * `bdjobs.com/h/jobs/jobdetails/<id>`, the legacy
 * `jobs.bdjobs.com/jobdetails.asp?id=<id>`, or any `?id=<id>` query form.
 *
 * A URL on any other host is rejected: the pattern must never lift a number
 * out of a foreign URL (e.g. an employer's own ATS link) and fetch whatever
 * bdjobs posting happens to carry that ID. Host and path are read through
 * real URL parsing, so look-alike hosts (bdjobs.com.evil.io) and userinfo
 * tricks (bdjobs.com@evil.io) fall on the reject side too.
 */
export function normalizeId(input: string): string | null {
  const trimmed = input.trim()
  if (/^\d{6,10}$/.test(trimmed)) return trimmed

  const hasScheme = /^https?:\/\//i.test(trimmed)
  if (hasScheme || /^[a-z0-9.-]+\.[a-z]{2,}(\/|$)/i.test(trimmed)) {
    let parsed: URL
    try {
      parsed = new URL(hasScheme ? trimmed : `https://${trimmed}`)
    } catch {
      return null
    }
    if (!BDJOBS_HOST.test(parsed.hostname)) return null
    const path = parsed.pathname.match(/\/jobdetails\/(?:[^/]*-)?(\d{6,10})\/?$/)
    if (path) return path[1]
    const q = parsed.searchParams.get("id")
    if (q && /^\d{6,10}$/.test(q)) return q
    return null
  }
  return null
}

interface DetailResponse {
  statuscode?: string
  message?: string
  data?: unknown[]
}

function emptyDetail(id: string, note: string): JobDetail {
  return {
    id,
    title: null,
    company: null,
    location: null,
    date: null,
    url: `${JOB_URL_BASE}/${id}`,
    deadline: null,
    salary: null,
    vacancies: null,
    titleBng: null,
    postedOn: null,
    description: null,
    jobContext: null,
    education: null,
    experience: null,
    skills: null,
    additionalRequirements: null,
    benefits: null,
    jobNature: null,
    companyBusiness: null,
    companyAddress: null,
    companyWeb: null,
    applyInstruction: null,
    applyEmail: null,
    applyUrl: null,
    found: false,
    note,
  }
}

/**
 * Map one jobDetails `data[0]` record to JobDetail. Field names are the
 * API's own (including its "Compnay"/"Benifits" typos — do not "fix" them).
 */
export function parseDetailRecord(rec: Record<string, unknown>, id: string): JobDetail {
  return {
    id: String(rec["JobId"] ?? id),
    title: clean(rec["JobTitle"] as string),
    company: clean(rec["CompnayName"] as string),
    location: clean(rec["JobLocation"] as string) ?? clean(rec["JobWorkPlace"] as string),
    date: isoDate(rec["PostedOn"]),
    url: `${JOB_URL_BASE}/${rec["JobId"] ?? id}`,
    deadline: isoDate(rec["Deadline"]),
    salary: clean(rec["JobSalaryRange"] as string),
    vacancies: rec["JobVacancies"] === null || rec["JobVacancies"] === undefined
      ? null
      : String(rec["JobVacancies"]),
    titleBng: null,
    postedOn: isoDate(rec["PostedOn"]),
    description: htmlToText(rec["JobDescription"] as string),
    jobContext: htmlToText(rec["Context"] as string),
    education: htmlToText(rec["EducationRequirements"] as string),
    experience: htmlToText(rec["experience"] as string),
    skills: clean(rec["SkillsRequired"] as string),
    additionalRequirements: htmlToText(rec["AdditionJobRequirements"] as string),
    benefits: htmlToText(rec["JobOtherBenifits"] as string),
    jobNature: clean(rec["JobNature"] as string),
    companyBusiness: clean(rec["CompanyBusiness"] as string),
    companyAddress: clean(rec["CompanyAddress"] as string),
    companyWeb: clean(rec["CompanyWeb"] as string),
    applyInstruction: htmlToText(rec["ApplyInstruction"] as string),
    applyEmail: clean(rec["ApplyEmail"] as string),
    applyUrl: clean(rec["ApplyURL"] as string),
    found: String(rec["JobFound"] ?? "").toLowerCase() === "true",
  }
}

export async function runDetail(opts: DetailOpts): Promise<number> {
  const id = normalizeId(opts.id)
  if (!id) {
    writeError(`Could not parse a bdjobs job ID from "${opts.id}"`, "BAD_ID")
    return 1
  }
  try {
    const body = (await jsonFetch(`${DETAIL_URL}?jobId=${encodeURIComponent(id)}`)) as
      | DetailResponse
      | null

    // Success on this subsystem is statuscode "0" (note: the search API uses
    // "1" — the two disagree by design). A posting can legitimately be
    // absent here while its search hit is fresh: the detail subsystem lags
    // newest listings and drops expired ones. That is a normal state, not a
    // CLI failure, so it exits 0 with null fields plus a note — /scrape's
    // Step 2 fetches details on brand-new hits and would otherwise read the
    // lag as a broken portal.
    const rec =
      body && body.statuscode === "0" && Array.isArray(body.data)
        ? (body.data[0] as Record<string, unknown> | undefined)
        : undefined

    if (!rec) {
      const note =
        body && typeof body.message === "string" && body.message.toLowerCase() !== "success"
          ? `detail subsystem has no record for this ID (${body.message}); posting may be under ~24h old or expired — search-result fields already carry its description`
          : "detail subsystem has no record for this ID; posting may be under ~24h old or expired — search-result fields already carry its description"
      const detail = emptyDetail(id, note)
      if (opts.format === "plain") {
        process.stdout.write(renderPlain(detail) + "\n")
      } else {
        process.stdout.write(JSON.stringify(detail, null, 2) + "\n")
      }
      return 0
    }

    const detail = parseDetailRecord(rec, id)

    if (opts.format === "plain") {
      process.stdout.write(renderPlain(detail) + "\n")
    } else {
      process.stdout.write(JSON.stringify(detail, null, 2) + "\n")
    }
    return 0
  } catch (e) {
    writeError(e instanceof Error ? e.message : String(e), "DETAIL_FAILED")
    return 1
  }
}

function renderPlain(j: JobDetail): string {
  const lines = [
    j.title ?? "(untitled)",
    `${j.company || "—"} · ${j.location || "—"}`,
    "",
    j.postedOn ? `Posted: ${j.postedOn}` : "",
    j.deadline ? `Deadline: ${j.deadline}` : "",
    j.jobNature ? `Nature: ${j.jobNature}` : "",
    j.salary ? `Salary: ${j.salary}` : "",
    j.vacancies ? `Vacancies: ${j.vacancies}` : "",
    "",
    j.description || "(no description)",
    "",
    j.education ? `Education:\n${j.education}` : "",
    j.experience ? `Experience:\n${j.experience}` : "",
    j.additionalRequirements ? `Additional requirements:\n${j.additionalRequirements}` : "",
    j.skills ? `Skills: ${j.skills}` : "",
    j.benefits ? `Benefits:\n${j.benefits}` : "",
    "",
    j.jobContext ? `Context:\n${j.jobContext}` : "",
    j.companyBusiness ? `Company business: ${j.companyBusiness}` : "",
    j.companyAddress ? `Address: ${j.companyAddress}` : "",
    j.companyWeb ? `Web: ${j.companyWeb}` : "",
    j.applyInstruction ? `Apply:\n${j.applyInstruction}` : "",
    j.applyEmail ? `Apply email: ${j.applyEmail}` : "",
    j.applyUrl ? `Apply URL: ${j.applyUrl}` : "",
    "",
    `URL: ${j.url}`,
  ]
  if (j.note) lines.push(`Note: ${j.note}`)
  return lines.filter((l) => l !== "").join("\n")
}
