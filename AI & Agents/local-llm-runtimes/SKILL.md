---
name: local-llm-runtimes
description: Use when local AI models need finding, moving, or serving.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [lm-studio, llama.cpp, ollama, local-llm, gguf]
    related_skills: [self-hosted-services, remote-linux-admin]
---

# Local LLM runtimes (LM Studio / llama.cpp / Ollama)

## When to Use
- A model was downloaded (by you or the user) but does not appear in LM Studio's model list.
- Installing or relocating models for LM Studio on this Windows PC.
- Deciding how to serve a local model from a headless Linux box (Chromebox) for API use.

## Setup facts (this user)
- LM Studio on Windows keeps its settings in `~/.lmstudio/settings.json`; the ONLY models folder it scans is the `downloadsFolder` value there (currently `D:\LLM Models`), not the default `~/.lmstudio/models`.
- `~/.lmstudio/hub/models/<publisher>/<model>/` contains only metadata (manifest.json, model.yaml, README, thumbnail) — the GGUF weights never live there. Do not treat its presence as a downloaded model.
- Required folder layout: `<downloadsFolder>/<publisher>/<Repo>-GGUF/*.gguf`. Vision models need BOTH the LLM gguf and `mmproj-model-f16.gguf` in the same folder, or the vision part will not load.
- The Chromebox (Linux) has no discrete GPU and a historically ~90%-full disk; models there run CPU-only — budget headroom and expect single-digit tok/s.

## Diagnosing "model downloaded but not showing in LM Studio"
1. `cat ~/.lmstudio/settings.json` and read `downloadsFolder` — this overrides any assumption about the default path.
2. Locate the weights: `find ~/.lmstudio -name '*.gguf'` (check size, not just existence).
3. If they sit outside `downloadsFolder`, move the whole `<publisher>/<model>` folder into it. A cross-drive `mv` is a copy+delete — verify byte sizes match the expected download sizes before declaring success.
4. Restart LM Studio (or reopen My Models) to rescan.
5. If it lists but refuses to load: update the llama.cpp runtime first (Ctrl+Shift+R in-app) — brand-new model architectures need a backend newer than a stale installed one.

## Serving models headless (Linux box)
- Never install LM Studio on a headless/server box — it is a GUI desktop app. Use `llama-server` (llama.cpp) or Ollama as a systemd service; same engine underneath, with an OpenAI-compatible endpoint the rest of the network can use.
- Reuse GGUF files already downloaded elsewhere: `llama-server` loads them directly (copy the files over — no re-download); Ollama keeps its own model store and needs its own copy.
- Check `df -h /` before adding models to the Chromebox.
