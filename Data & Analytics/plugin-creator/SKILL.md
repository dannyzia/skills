---
name: plugin-creator
description: "Create a valid local MiniMax Plugin package and place it at {{DATA_DIR}}/plugins/<plugin-directory / . Use the active data directory exactly as rendered in this skill; do not assume ~/.minimax , because profiles may resolve to another directory."
  Create, update, and validate a local MiniMax Plugin V1 package inside the active MiniMax Code
  Desktop data directory. Use when the user asks to create a custom Plugin, combine MCP servers
  and Skills into a Plugin, or repair a locally imported MiniMax Plugin. The output lives under
  {{DATA_DIR}}/plugins/ and is not an official Marketplace or another coding assistant's Plugin.
---

# Local MiniMax Plugin Creator

Create a valid local MiniMax Plugin package and place it at
`{{DATA_DIR}}/plugins/<plugin-directory>/`. Use the active data directory exactly as rendered in
this skill; do not assume `~/.minimax`, because profiles may resolve to another directory.

Local MiniMax Plugins support MCP and Skill capabilities. Local App references are ignored by the
Desktop runtime, so `apps` must be `[]` and no `*.app.json` file should be created. Hooks are not
supported.

## Establish the request

Collect only missing information:

1. Plugin name and optional display name.
2. Purpose, author, SemVer version, category, and one or more example queries.
3. An optional icon explicitly supplied by the user. When absent, use the bundled icon pool for the
   selected category; do not ask the user to provide or generate one.
4. At least one effective capability:
   - one or more MCP servers; or
   - one or more Skills.

If the user asks for an App-only Plugin, Plugin Hook, Marketplace publication, or regional
CN/overseas distribution, explain that this local creator does not implement that request. Do not
silently create a package whose only declared capability is ignored.

Normalize machine-readable names to lowercase kebab case. Plugin and MCP names must match
`^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$`; keep portable ASCII file and directory names. Do not invent
an MCP endpoint, executable, credential, or Connector provider.

## Inspect before writing

Resolve the target as `{{DATA_DIR}}/plugins/<plugin-directory>/`.

- If the target already exists, read its complete manifest and referenced capability files before
  changing anything. Preserve unrelated files and capabilities.
- Ask before replacing a different Plugin or deleting existing files.
- Bump the SemVer version when updating package content.
- Reject symlinked package directories or references that escape the Plugin root.
- Never write a repository-level Marketplace catalog. This directory is the installed local package
  itself.

## Build the package

Read [references/local-plugin-v1.md](references/local-plugin-v1.md) before creating files. Follow
its manifest and capability shapes exactly.

Create this structure without an extra wrapper directory:

```text
{{DATA_DIR}}/plugins/<plugin-directory>/
  .minimax-plugin/plugin.json
  <icon>.png|jpg|jpeg|webp
  <servers>.mcp.json
  skills/<skill-name>/SKILL.md
  <files used by stdio MCP servers>
```

Apply these rules:

- Keep the Plugin name identical in the directory and manifest.
- Write UTF-8 text without BOM, use two-space JSON indentation, and end text files with a newline.
- Keep `apps` as an empty array. Make at least one of `mcpServers` or `skills` non-empty.
- List every effective MCP and Skill file in `.minimax-plugin/plugin.json`.
- Keep empty arrays for unused capability types.
- Use only portable relative `/` paths in the manifest. Do not use absolute paths, `..`,
  backslashes, symlinks, native binaries, installers, or lifecycle scripts.
- Keep the icon inside the package and ensure its bytes match its PNG/JPEG/WebP extension.

### Icon selection

Unless the user explicitly supplied an icon, read
[references/category-icons.md](references/category-icons.md), select the row matching the manifest
`category`, enumerate the PNG files directly inside the listed directory, randomly choose one PNG,
and copy it into the Plugin package as `icon.png`. Resolve the directory relative to the directory
containing this loaded `SKILL.md`. Reference `icon.png` from the manifest; never reference the
built-in Skill asset directly. The choice need not be cryptographically random, but do not always
default to the first candidate.

### MCP capability

Use only `stdio`, `streamable-http`, or `sse`.

- For `stdio`, set `command` to a PATH-resolved executable or interpreter with no slash. Reference
  package scripts through explicit relative `args`, for example `node` plus `./server.js`.
- For remote transports, require a real HTTP(S) URL.
- Do not add `http` aliases, OAuth, `auth`, refresh configuration, or embedded credentials.
- Keep any bundled script portable across Windows, macOS, and Linux. Prefer Node.js or another
  interpreter known to exist in the user's environment.
- If network access permits, connect and run `tools/list`; otherwise report that runtime
  reachability is still unverified.

### Skill capability

Put each Skill at `skills/<skill-name>/SKILL.md`. Start with YAML frontmatter whose `name` equals
the directory name and whose `description` clearly states behavior and trigger conditions. Write the
reusable procedure after the frontmatter.

For a complex Skill, load `skill-creator` for authoring guidance, but override its output scope: the
file must remain inside this Plugin package rather than `{{DATA_DIR}}/skills/`.

## Work cross-platform

Prefer the Desktop Read, Write, and Edit tools for text files. Use the shell only when necessary for
directory creation, binary copying, or validation.

- On Windows, use PowerShell syntax and UTF-8-safe file operations. Do not use Bash commands,
  `/tmp`, Unix path separators in filesystem commands, or executable-bit assumptions.
- On macOS or Linux, use the active shell normally.
- In manifest references, always use portable `/` paths regardless of the host platform.

Do not print or copy secrets into chat, logs, manifests, MCP headers, or environment maps.

## Validate before reporting success

Review the whole package, not only the last file changed:

1. Parse every JSON file and reject duplicate keys, comments, trailing commas, BOMs, or non-object
   roots.
2. Verify every required manifest field, SemVer version, category, example query, and referenced
   file against [references/local-plugin-v1.md](references/local-plugin-v1.md). When a bundled
   category icon was used, verify it came from the matching row in
   [references/category-icons.md](references/category-icons.md).
3. Verify every Skill frontmatter name matches its directory and has a non-empty description.
4. Verify each MCP server uses one supported transport and contains no unsupported auth fields.
5. Verify there is at least one effective MCP or Skill capability and that `apps` is empty.
6. Verify no path escapes the Plugin root and no conflicting MiniMax/third-party manifest is
   present.
7. Re-read the final files from `{{DATA_DIR}}/plugins/<plugin-directory>/`.

After writing, allow MiniMax Code's automatic local Plugin rescan to finish and verify that the
package appears as a Local Plugin without scan diagnostics. Do not ask the user to refresh or
restart unless automatic recognition actually fails. A newly discovered local Plugin is enabled by
default; if the user previously disabled the same canonical directory, preserve that choice.

## Report the result

Summarize:

- final absolute Plugin directory;
- name, version, category, icon, example queries, and MCP/Skill capability names;
- created and updated files;
- static validation and optional MCP `tools/list` results;
- whether Desktop refresh/runtime recognition was verified;
- any missing icon, external endpoint check, executable dependency, or user action.
