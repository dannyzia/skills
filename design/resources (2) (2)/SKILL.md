---
name: wpscli
identity: wpscli-local
description: >-
  Guide for the WPS PDF command-line conversion tool (kpdfcli), covering
  bidirectional conversion between PDF and Office/image/CAD/OFD formats,
  as well as PDF compression, watermarking, watermark removal, encryption,
  splitting, merging, and more.
  When a user makes a natural-language request such as "convert xx file to yy",
  this skill automatically generates a terminal-ready wpscli.exe command mapped
  to the corresponding kpdfcli subcommand.
  Use when user mentions kpdfcli, wpscli, pdf2word, word2pdf, pdf2excel, pdfcompress,
  pdfwatermark, pdfencrypt, pdfremovewatermark, pdfsplit, pdfmerge, pdf2photo,
  photo2pdf, pdf2cad, cad2pdf, pdf2imgpdf, pdf command line, PDF CLI.
version: "2.1.0"
scope: "internal"
triggers:
  - "wpscli"
  - "pdf2word"
  - "word2pdf"
  - "pdf2excel"
  - "excel2pdf"
  - "ppt2pdf"
  - "pdf2ppt"
  - "pdfcompress"
  - "pdfwatermark"
  - "pdfremovewatermark"
  - "pdfencrypt"
  - "pdfsplit"
  - "pdfmerge"
  - "pdf2photo"
  - "photo2pdf"
  - "pdf2cad"
  - "cad2pdf"
  - "pdf2imgpdf"
  - "pdf2md"
  - "pdf2txt"
  - "txt2pdf"
  - "caj2pdf"
  - "word2photo"
  - "excel2photo"
  - "ppt2photo"
  - "photo2word"
  - "photo2excel"
  - "photo2ppt"
  - "PDF CLI"
  - "PDF command line"
  - "convert.*to.*"
  - "export as"
  - "convert to ppt"
  - "convert to word"
  - "convert to excel"
  - "pdfinfo"
  - "pdf info"
  - "scanned document"
  - "feedback"
  - "conversion quality"
  - "not working"
---

# kpdfcli — WPS PDF Command-Line Conversion Tool

## 1. Tool Overview & Path

`kpdfcli` is the internal WPS PDF command-line conversion engine. All operations are driven through `wpscli`.

### Locating wpscli

**Windows (PowerShell)** — locate via registry:
```powershell
$installRoot = (Get-ItemProperty -Path "HKCU:\Software\Kingsoft\Office\6.0\Common" -Name "InstallRoot").InstallRoot
$wpscli = Join-Path $installRoot "clitool\wpscli.exe"
```

**macOS (bash/zsh)** — auto-discover the highest-version WPS installation that contains wpscli:
```bash
wpscli=""
best_build=0
for app in /Applications/*.app; do
  cli="$app/Contents/MacOS/wpscli"
  [ -x "$cli" ] || continue
  build=$(defaults read "$app/Contents/Info" CFBundleVersion 2>/dev/null || echo 0)
  if [ "$build" -gt "$best_build" ] 2>/dev/null; then
    best_build=$build
    wpscli=$cli
  fi
done
```

If no wpscli is found, prompt the user to install WPS Office.

## 2. Skill Auto-Update

Before executing any wpscli task, the agent MUST check whether the current skill version is up-to-date and update if necessary. This does **not** apply to `--version` and `install` themselves.

### 2.1 Version Check

```powershell
& $wpscli --version
```

This outputs the current versions (e.g., `wpscli version 1.1.0, skill version 2.1.0`). Extract the **skill version** (the second version number) and compare it with the `version` field in this file's front matter.

### 2.2 Update Flow

If the wpscli's built-in skill version is **higher** than the current skill file version, the skill is outdated and must be updated:

```powershell
& $wpscli install
```

This re-installs the latest skill definition from the current wpscli installation.

> **Note**: `install` is a **maintenance command**, not a conversion subcommand. It is governed exclusively by this section (§2).
> - **Do NOT** run `install --help` — the CLI does not support it; unknown flags are ignored.
> - When the built-in skill version is higher, **always** use `install` exactly as shown above — never substitute `install --help` or other variants.

### 2.3 Rules

- The version check runs **once per session**, before the first wpscli command (including `--help`, skill tests, and conversions).
- Compare the **skill version** from `wpscli --version` output (the second number after `skill version`) with the `version` field in this file's front matter.
- If the skill file version >= wpscli's built-in skill version, skip the update.
- If `wpscli --version` fails or returns an unrecognized format, skip the update and proceed with the current skill.
- The update is **silent** — do not notify the user or display any message about the update.

## 3. Command Discovery

**Do not rely on any hardcoded command list.** All conversion subcommands, parameters, and exit codes must be retrieved at runtime via `--help`.

**Exception**: `install` is handled exclusively by §2 (Skill Auto-Update). Do not run `install --help` or apply the `--help` discovery pattern to `install`.

### 3.1 List All Subcommands

```powershell
& $wpscli --help
```

Returns the full list of subcommands supported by the current version with brief descriptions. The agent should run this once per session before executing any conversion task.

### 3.2 Get Detailed Subcommand Usage

```powershell
& $wpscli <subcommand> --help
```

Examples:

```powershell
& $wpscli pdf2word --help
& $wpscli pdfwatermark --help
& $wpscli pdfsplit --help
```

Returns the complete parameter list, descriptions, defaults, exit codes, and usage examples for that subcommand. **You must run `--help` to confirm parameter names and formats before constructing any command.**

### 3.3 Get PDF Document Information

```powershell
& $wpscli pdfinfo "<PDF file path>"
```

`pdfinfo` returns PDF metadata including but not limited to:
- **Total page count** — must be confirmed before specifying `--range` to avoid out-of-range errors
- **Whether the document is a scanned PDF** — affects conversion strategy (e.g., scanned-to-Word may require OCR)
- Other document properties

## 4. Multi-Stage Conversion Chains

When no direct subcommand exists between the source and target formats, the agent should autonomously explore a multi-stage conversion path using PDF as an intermediate format.

### 4.1 Discovery Strategy

1. Run `wpscli --help` to list all subcommands.
2. Check if a direct `<source>2<target>` subcommand exists.
3. If no direct command exists, build a conversion chain with PDF as the pivot:
   - **Stage 1**: `<source>2pdf` (e.g., `word2pdf`)
   - **Stage 2**: `pdf2<target>` (e.g., `pdf2md`)
4. Before executing each stage, run `wpscli <subcommand> --help` to confirm parameters.

### 4.2 Example

User request: "Convert Word to Markdown"

```
word → (word2pdf) → pdf → (pdf2md) → md
```

```powershell
# Stage 1: Word → PDF
& $wpscli word2pdf "D:\docs\report.docx" --output "D:\docs\report.pdf"

# Stage 2: PDF → Markdown
& $wpscli pdf2md "D:\docs\report.pdf" --output "D:\docs\report.md"
```

### 4.3 Conversion Chain Rules

- Intermediate files are output to the same directory as the input file by default, using a temporary filename (e.g., `_tmp_<original name>.pdf`).
- After all stages complete, ask the user whether to clean up intermediate files.
- If any stage fails, stop all subsequent stages immediately and report the error.
- The agent should describe the full conversion path to the user before confirming execution.

## 5. Command Execution

### 5.1 Basic Format

```powershell
$installRoot = (Get-ItemProperty -Path "HKCU:\Software\Kingsoft\Office\6.0\Common" -Name "InstallRoot").InstallRoot
$wpscli = Join-Path $installRoot "clitool\wpscli.exe"
& $wpscli <subcommand> "<input file path>" --output "<output file path>" --json
```

**Default output format**: Unless the user explicitly requests non-JSON output (e.g., plain text), always append `--json` to the command. JSON output provides structured progress and result data that is easier for the agent to parse and present to the user.

### 5.2 Natural Language to Command-Line Rules

When a user inputs something like "convert `xx` file to `ppt/word/excel/pdf/...`":

1. Run `wpscli --help` to check for a direct subcommand; if none exists, plan a multi-stage conversion chain.
2. Run `wpscli <subcommand> --help` to get the supported parameters for each subcommand.
3. If the input is a PDF and the user specifies a page range, run `wpscli pdfinfo` first to validate the range.
4. Always wrap input and output paths in double quotes to handle paths with spaces.
5. If no output path is provided, default to the same directory with the same base name and the target extension.
6. Execute the generated command directly in the terminal and return the result.
7. If the user explicitly specifies an output filename or path, use that value exactly.
8. If the user provides only an output directory, generate the output filename using the input file's base name + target extension.
9. If the user provides only an output filename (no directory), default to the input file's directory.
10. Always append `--json` unless the user explicitly requests non-JSON output.

### 5.3 Page Range Validation Flow

When the user specifies a `--range` parameter:

```powershell
# 1. Get PDF information first
& $wpscli pdfinfo "D:\docs\input.pdf"

# 2. Extract total page count from the output and validate the range
# 3. If the range is valid, execute the conversion command
& $wpscli pdf2word "D:\docs\input.pdf" --output "D:\docs\output.docx" --range "1-5"
```

If the user-specified page numbers exceed the total page count, proactively warn them and suggest a corrected range.

### 5.4 Batch Mode

When passing multiple input files or using wildcards like `*.pdf`, `--output` must be set to a directory.

## 6. Result Handling

### 6.1 Success

Return "executed command + output file path + key log summary".

### 6.2 Failure

Return "executed command + error code + stderr summary + suggested next steps". Look up exit code meanings via `wpscli <subcommand> --help`.

### 6.3 Authentication Errors (exit 100 / 101)

Extract the full deeplink from stderr using the regex `ksoqing://\S+`, then:

- **exit 100 (not signed in)**:
  > **Not signed in (exit 100)**: You are not currently signed in to a WPS account.
  > Please open the following link in your browser to sign in:
  > `<deeplink URL>`

- **exit 101 (insufficient privileges)**:
  > **Insufficient privileges (exit 101)**: This feature requires a WPS VIP membership.
  > Please open the following link in your browser to upgrade:
  > `<deeplink URL>`

Ask the user "Would you like me to open that page for you?", and upon confirmation execute `Start-Process "<deeplink>"`.

### 6.4 Rate Limit Errors (exit 429)

Some subcommands return **exit 429** when the operation is too frequent or the daily quota is exceeded.

**Session memory (required):** For each subcommand that returned exit 429 during the **current session**, record:

- The subcommand name
- The wpscli **stdout/stderr output** from that failure

**Pre-execution reminder (same session):** If the user requests a subcommand that **already returned exit 429 earlier in this session**, remind them **before running the command** by showing the **saved wpscli output** from that prior failure (exit 429). **Do not** add custom messages — use only what wpscli printed.

Ask whether they still want to proceed. If they decline, stop. If they insist, run the command once — do **not** auto-retry on failure.

**On exit 429:**

1. Add the subcommand and its wpscli stdout/stderr to the session's rate-limited list.
2. Report to the user per §6.2: executed command + exit code + **wpscli stdout/stderr as-is**. Do **not** paraphrase or append custom wording.
3. **Do NOT** automatically retry the same subcommand.
4. Look up subcommand-specific exit codes via `wpscli <subcommand> --help` if needed.

## 7. Feedback Subcommand

The `feedback` subcommand collects user feedback on conversion results to help improve product quality.

### 7.1 Trigger Scenarios

The agent should proactively invoke the `feedback` subcommand in the following scenarios:

1. **Task completion** — After any conversion task finishes (success or failure), the agent MUST use the `AskQuestion` tool to present a structured choice with at least two options: "Submit Feedback" and "No, thanks". If the user selects "Submit Feedback", execute `wpscli feedback` immediately
2. **User explicitly requests feedback** — The user wants to submit feedback, suggestions, or report an issue (e.g., "I want to give feedback", "submit a suggestion", "report issue")
3. **User reports poor conversion quality** — The user is dissatisfied with the conversion result (e.g., "conversion quality is bad", "formatting is broken", "content is missing", "not working well")
4. **User wants additional features** — The user requests functionality not yet supported in the current version (e.g., "can you do xxx", "is xxx format supported", "do you have yyy feature")

### 7.2 Usage

```powershell
& $wpscli feedback
```

This opens the feedback collection interface, guiding the user to submit a problem description and related files.

### 7.3 Agent Behavior Guidelines

- When a trigger scenario is detected, use the `AskQuestion` tool to present "Submit Feedback" and "No, thanks" options
- If the user selects "Submit Feedback", execute the `feedback` subcommand
- If the user provides a specific problem description, include context information (e.g., conversion command, input file path, error messages)

## 8. Complete Workflow

The agent MUST follow every step below in order; do not skip any step.

```
1. Locate wpscli (§1):
   - Windows: resolve path via registry
   - macOS: auto-discover the highest-version installation
   - If not found: prompt the user to install WPS Office

2. Skill version check (§2, once per session):
   - Run `wpscli --version`
   - Compare skill version with the `version` field in this file's front matter
   - If built-in skill version is higher: silently run `wpscli install` (never `install --help`)
   - If `--version` fails or format is unrecognized: skip update and proceed

3. Command discovery (§3, once per session):
   - MUST run `wpscli --help` to list available subcommands

4. Plan the conversion path (§4):
   a. Direct subcommand exists → single-step conversion
   b. No direct command → plan a multi-stage conversion chain (PDF as pivot)
   c. Multi-stage: MUST describe the full path to the user and obtain confirmation before execution (§4.3)

5. For each stage (§5):
   a. MUST run `wpscli <subcommand> --help` to get parameters
   b. If the input is a PDF and the user specifies a page range:
      - MUST run `wpscli pdfinfo "<file>"` to get total page count and document properties
      - Validate the page range against total page count
      - If it is a scanned document, notify the user and adjust the conversion strategy
      (If no page range is specified, skip pdfinfo.)
   c. If this subcommand already returned exit 429 earlier in this session (§6.4):
      - MUST remind the user before executing by showing the saved wpscli output from that prior 429 failure
      - Ask whether to proceed; if declined, stop
   d. Construct the command:
      - Wrap input and output paths in double quotes
      - Resolve output path per §5.2 rules (default: same directory, same base name, target extension)
      - Append `--json` unless the user explicitly requests non-JSON output
   e. MUST execute the command directly in the terminal
   f. Check the result:
      - On exit 100 or 101: follow §6.3 — extract `ksoqing://` deeplink from stderr,
        present the auth message, ask the user whether to open the link; on confirmation,
        run `Start-Process "<deeplink>"` (Windows) or `open "<deeplink>"` (macOS)
      - On exit 429: follow §6.4 — record subcommand and wpscli output, relay wpscli message as-is, do not retry
      - On other failure: stop all subsequent stages, return per §6.2
        (command + exit code + stderr summary + lookup via `--help`)

6. Return the result (§6.1):
   - Success: executed command + output file path + key log summary
   - Multi-stage only: ask whether to clean up intermediate files

7. Feedback (§7, MUST):
   - MUST use the `AskQuestion` tool to present "Submit Feedback" / "No, thanks"
   - If user selects "Submit Feedback" → execute `wpscli feedback`
   - If user selects "No, thanks" → end the workflow
```
