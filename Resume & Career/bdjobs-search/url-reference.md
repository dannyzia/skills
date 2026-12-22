# Bdjobs URL Reference

The JSON APIs behind bdjobs.com's Angular SPA (served from `bdjobs.com/h/jobs/`),
reached directly on `gateway.bdjobs.com`. No authentication required.

> Personal use only — bdjobs' robots.txt disallows automated access sitewide
> (`User-agent: * / Disallow: /` on bdjobs.com, www.bdjobs.com, jobs.bdjobs.com);
> keep volume low. These are the endpoints the bdjobs web app itself calls.

## Search

```
GET https://gateway.bdjobs.com/recruitment-account-test/api/JobSearch/GetJobSearch
```

Query params (verified live 2026-10-03):

| Param | Meaning | Example |
|-------|---------|---------|
| `isPro` | Include premium/pro ads | `1` (always send it; ads are omitted otherwise) |
| `rpp` | Results per page (50 is bdjobs' own page size) | `50` |
| `pg` | Page number, 1-indexed | `1`, `2`, … |
| `keyword` | Free-text query (English or Bengali) | `supply chain`, `সাপ্লাই চেইন` |
| `workPlace` | Workplace/district filter, spelled as bdjobs spells it | `Dhaka`, `Gazipur` |
| `postedWithin` | Posted within N days | `14` |

Any query string at all on `api.bdjobs.com/Jobs/api/JobSearch/GetJobSearch` (the
SSR host the homepage uses) returns an empty result set — that host only serves
its parameter-less default listing. All parameterized calls must go to the
gateway host. Misspelled parameter names on the gateway are silently ignored
(no filter applied, no error), which makes typo'd filters dangerous: a search
that "returned everything" usually means a param name was wrong. The CLI
rejects unknown flags client-side for exactly this reason.

Response: `{ "message": "Success", "statuscode": "1", "common": {...}, "data": [...], "premiumData": [...] }`.
Success is **`statuscode: "1"`** (the detail API below uses `"0"` — the two
disagree by design). Meta lives under `common`:
`total_records_found`, `totalpages`, `total_vacancies`. Each `data[]` record:

| Field | Meaning |
|-------|---------|
| `Jobid` | Numeric job ID — everything keys off this |
| `jobTitle` / `JobTitleBng` | English title / Bengali title (when the posting has one) |
| `companyName` | Employer name |
| `location` / `WorkPlace` | District / workplace area strings |
| `publishDate` | ISO datetime, e.g. `2026-10-03T11:49:00Z` |
| `deadline` / `deadlineDB` | Display string (`"Nov 02, 2026"`) / ISO datetime |
| `Salary`, `Vacancies`, `JobType`, `JobLang`, `lantype` | Display salary, vacancy count, type/language markers |
| `jobDescription`, `jobContext`, `eduRec`, `experience` | Full HTML blocks — descriptions ship inline with search results |
| `logo`, `logoUrl`, `standout`, `isEarlyAccess`, `OnlineJob`, `AdType`, `Cat_id` | Presentation/booth-keeping fields |

## Detail

```
GET https://gateway.bdjobs.com/ActtivejobsTest/api/JobSubsystem/jobDetails?jobId=<id>
```

Success is **`statuscode: "0"`** with `data[0].JobFound: "True"`; anything else
(`statuscode: "1"`, `"data not found"`) means the subsystem has no record for the
ID — which happens for postings under roughly 24 hours old (the subsystem lags
the search index) and for expired ones. Treat "not found" as a normal state,
not an error. `data[0]` fields (names are the API's own, typos included —
do not "fix" them, they are part of the contract):

| Field | Meaning |
|-------|---------|
| `JobId`, `JobTitle`, `CompnayName` (sic) | Identity |
| `PostedOn`, `Deadline` | ISO datetimes |
| `JobDescription`, `Context`, `EducationRequirements`, `AdditionJobRequirements` (sic), `experience` | HTML blocks |
| `SkillsRequired` | Plain string |
| `JobSalaryRange`, `JobSalaryMinSalary`, `JobSalaryMaxSalary`, `JobOtherBenifits` (sic) | Compensation |
| `JobNature`, `JobWorkPlace`, `JobLocation`, `JobVacancies` | Role attributes |
| `CompanyBusiness`, `CompanyAddress`, `CompanyWeb`, `JobLOgoName` (sic) | Company info |
| `ApplyInstruction`, `ApplyEmail`, `ApplyURL`, `OnlineApply`, `HardCopy`, `JobSource` | How to apply |

## Posting URL (human-facing)

```
https://bdjobs.com/h/jobs/jobdetails/<Jobid>
```

(The legacy `jobs.bdjobs.com/jobdetails.asp?id=<id>` redirects here. The SPA
shell at that URL is an Angular app; the JSON APIs above are where its data
comes from.)

## Notes

- `hotjobs.bdjobs.com` has no robots.txt at all; the three main hosts all disallow everything for unidentified agents.
- Bengali search: the `keyword` param matches Bengali postings (e.g. `সাপ্লাই চেইন`); Bengali titles also ride along on English-search hits via `JobTitleBng`.
- Respect rate limits — the CLI backs off on 429/5xx with exponential backoff and jitter.
