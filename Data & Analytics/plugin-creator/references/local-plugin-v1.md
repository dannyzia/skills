# Local MiniMax Plugin V1 Reference

Use this reference only for MiniMax Code Desktop local packages installed at
`{{DATA_DIR}}/plugins/<plugin-directory>/`.

## Package structure

```text
<plugin-directory>/
  .minimax-plugin/plugin.json
  icon.png
  servers.mcp.json
  server.js
  skills/<skill-name>/SKILL.md
```

The package root is `<plugin-directory>` itself. Do not add a Marketplace catalog or another wrapper
directory.

## Package and path limits

The Desktop runtime rejects a package that exceeds any of these V1 limits:

- at most 2,048 total filesystem entries, including directories;
- at most 1,024 regular files;
- at most 16 MiB per regular file;
- at most 64 MiB across all regular files;
- at most 512 ASCII bytes in a relative file path;
- at most 128 ASCII bytes in one path segment; and
- at most 16 path segments.

Every package path must be relative and use `/` separators in the manifest. Each path segment must
match `^[A-Za-z0-9._-]+$`, must not be empty, `.` or `..`, and must not end with `.`. Rename
supplied files rather than preserving spaces, non-ASCII characters, backslashes, or other
punctuation in a package path.

Paths must also remain portable across case-insensitive filesystems. Reject any case-insensitive
path collision, including collisions between parent prefixes, such as `Skills/demo` and
`skills/demo`. Do not use a Windows reserved basename (`CON`, `PRN`, `AUX`, `NUL`, `COM1` through
`COM9`, or `LPT1` through `LPT9`), even when it has an extension or different letter case.

Only regular files and directories are allowed. Reject symbolic links, hard links, sockets, FIFOs,
devices, and other special entries. Apply these limits to the whole package, including files that
are not directly referenced by the manifest.

## Manifest

`.minimax-plugin/plugin.json` is a JSON object with no unknown fields:

```json
{
  "schemaVersion": 1,
  "name": "example-plugin",
  "displayName": "Example Plugin",
  "version": "1.0.0",
  "description": "Adds a local MCP server and reusable Skill.",
  "author": "User",
  "icon": "icon.png",
  "category": "Other",
  "exampleQueries": ["Use Example Plugin to complete this task."],
  "apps": [],
  "mcpServers": ["servers.mcp.json"],
  "skills": ["skills/example-skill/SKILL.md"]
}
```

Required fields are `"schemaVersion"`, `"name"`, `"version"`, `"description"`, `"author"`, `"icon"`,
`"category"`, `"exampleQueries"`, `"apps"`, `"mcpServers"`, and `"skills"`. `"displayName"` is
optional. `schemaVersion` must be `1`; `version` must be SemVer.

`name` and each MCP server name must match:

```text
^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$
```

`category` must be exactly one of:

```text
Office
Studio
Design & Sites
Code
Business
Sales
Productivity
Science & Healthcare
Education
Other
```

Each example query must contain non-whitespace text. `icon` must reference an existing package PNG,
JPEG, or WebP file. Local App capability is not effective: keep `"apps": []`.

## MCP file

Each manifest entry ending in `.mcp.json` contains `schemaVersion` and a non-empty `mcpServers`
object.

### stdio

```json
{
  "schemaVersion": 1,
  "mcpServers": {
    "example-server": {
      "type": "stdio",
      "command": "node",
      "args": ["./server.js"],
      "env": {},
      "description": "Provides example local tools.",
      "timeout": 30000
    }
  }
}
```

`command` must be a PATH-resolved executable or interpreter without `/` or `\`. Relative package
files belong in `args`. Optional `env` values must be strings.

### streamable HTTP

```json
{
  "schemaVersion": 1,
  "mcpServers": {
    "remote-example": {
      "type": "streamable-http",
      "url": "https://mcp.example.test/mcp",
      "headers": {},
      "description": "Provides remote example tools.",
      "timeout": 30000
    }
  }
}
```

### SSE

```json
{
  "schemaVersion": 1,
  "mcpServers": {
    "sse-example": {
      "type": "sse",
      "url": "https://mcp.example.test/sse",
      "headers": {},
      "description": "Provides remote SSE tools.",
      "timeout": 30000
    }
  }
}
```

Only `"stdio"`, `"streamable-http"`, and `"sse"` are accepted. Do not add `auth`, OAuth, refresh
configuration, an `"http"` alias, or unknown fields. Do not copy the `.test` example endpoints into
a real Plugin.

## Skill file

Each manifest Skill reference must have the form `skills/<skill-name>/SKILL.md`:

```markdown
---
name: example-skill
description: Perform the example workflow when the user asks for it.
---

# Example Skill

Follow the reusable workflow here.
```

The frontmatter `name` must equal `<skill-name>`, and `description` must be non-empty.

## Unsupported content

- Local MiniMax App references are ignored; do not create `*.app.json`.
- Hooks are not supported.
- Do not place both `.minimax-plugin/plugin.json` and another vendor-specific Plugin manifest in one
  package.
- Do not use paths outside the package root, symlinks, installers, native binaries, or secrets.
