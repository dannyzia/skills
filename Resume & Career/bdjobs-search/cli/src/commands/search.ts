import {
  SEARCH_URL,
  RPP,
  jsonFetch,
  parseSearchRecord,
  writeError,
  type JobCard,
} from "../helpers.js"

export interface SearchOpts {
  query?: string
  location?: string
  jobage?: number // days -> bdjobs' postedWithin param
  page: number
  limit?: number
  format: "json" | "table" | "plain"
}

export function buildUrl(opts: SearchOpts): string {
  const params = new URLSearchParams()
  params.set("isPro", "1") // include premium ads — verified ignored otherwise
  params.set("rpp", String(RPP))
  params.set("pg", String(Math.max(1, opts.page)))
  if (opts.query) params.set("keyword", opts.query)
  if (opts.location) params.set("workPlace", opts.location)
  if (opts.jobage !== undefined && opts.jobage > 0 && opts.jobage < 9999) {
    params.set("postedWithin", String(opts.jobage))
  }
  return `${SEARCH_URL}?${params.toString()}`
}

function renderTable(cards: JobCard[]): string {
  if (cards.length === 0) return "No results."
  const rows = cards.map((c) => {
    const id = c.id.padEnd(8)
    const title = (c.title || "").slice(0, 38).padEnd(38)
    const company = (c.company || "—").slice(0, 24).padEnd(24)
    const loc = (c.location || "—").slice(0, 16).padEnd(16)
    const date = (c.date || "—").padEnd(10)
    return `${id} ${title} ${company} ${loc} ${date} ${c.deadline || "—"}`
  })
  const header =
    "ID".padEnd(8) +
    " " +
    "TITLE".padEnd(38) +
    " " +
    "COMPANY".padEnd(24) +
    " " +
    "LOCATION".padEnd(16) +
    " " +
    "POSTED".padEnd(10) +
    " DEADLINE"
  return [header, "-".repeat(header.length), ...rows].join("\n")
}

interface SearchResponse {
  statuscode?: string
  message?: string
  common?: { total_records_found?: number; totalpages?: number; total_vacancies?: number }
  data?: unknown[]
}

export async function runSearch(opts: SearchOpts): Promise<number> {
  try {
    const body = (await jsonFetch(buildUrl(opts))) as SearchResponse | null
    if (!body) {
      writeError("Search request returned no body", "SEARCH_FAILED")
      return 1
    }
    // The search API signals success with statuscode "1"; anything else is a
    // failure ("data not found"-style messages surface here too).
    if (body.statuscode !== "1") {
      writeError(
        `Search failed: ${body.message ?? `statuscode ${body.statuscode}`}`,
        "SEARCH_FAILED",
      )
      return 1
    }
    let cards = (body.data ?? [])
      .filter((r): r is Record<string, unknown> => r !== null && typeof r === "object")
      .map(parseSearchRecord)
      .filter((c) => c.id !== "")
    if (opts.limit !== undefined && opts.limit >= 0) cards = cards.slice(0, opts.limit)

    if (opts.format === "table") {
      process.stdout.write(renderTable(cards) + "\n")
    } else if (opts.format === "plain") {
      process.stdout.write(
        cards
          .map(
            (c) =>
              `${c.title}\n  ${c.company || "—"} · ${c.location || "—"} · posted ${c.date || "—"} · deadline ${c.deadline || "—"}\n  id: ${c.id}\n  ${c.url}`,
          )
          .join("\n\n") + "\n",
      )
    } else {
      process.stdout.write(
        JSON.stringify(
          {
            meta: {
              count: cards.length,
              page: opts.page,
              total: body.common?.total_records_found ?? null,
              totalPages: body.common?.totalpages ?? null,
            },
            results: cards,
          },
          null,
          2,
        ) + "\n",
      )
    }
    return 0
  } catch (e) {
    writeError(e instanceof Error ? e.message : String(e), "SEARCH_FAILED")
    return 1
  }
}
