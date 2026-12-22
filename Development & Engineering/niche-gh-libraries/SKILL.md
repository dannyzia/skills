---
name: niche-gh-libraries
description: >-
  Picks niche GitHub libraries to unslop AI designs, using cinematic 3D, shader effects, liquid glass, GPU transitions, and animated backgrounds. Use this skill whenever the user asks to make an AI-generated website, landing page, or app look less generic, more cinematic, more polished, or less slop, even if they do not ask for niche GitHub libraries by name. Covers ThreeUI, Shader Lab, Glisse, GL Transitions, and React Bits. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# Niche GH Libraries to Unslop AI Designs

From Charles Liu — '10/10 niche GH libraries to unslop your AI designs (part 2)' — five libraries shown with live demos. Each library fixes one kind of generic AI design: flat 3D, flat shaders, flat glass, flat transitions, or flat backgrounds.

## When to use this skill

Use it when:
- The user says an AI-generated design looks generic, flat, or like slop
- The user wants a cinematic landing page, shader effect, liquid glass UI, smooth transition, or animated background
- The user asks for GitHub libraries, tools, or repos for web design polish

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the five web libraries shown in the reel.

## Before you start

- No external tools are required to pick a library. Installing a library is a separate step the user must do in their own project.
- GitHub links were not shown in the reel. The creator asks viewers to comment repos for the links. Do not invent a GitHub URL, install command, or star count for any library except the React Bits star count given in the reel.
- If the user has no specific screen or effect to fix, ask which effect they want before picking a library.

## Workflow

### 1. Cinematic 3D and shaders

**Tip 1 — ThreeUI for cinematic 3D landing pages** · Evidence: Medium · Default + Confirm
- Creator says: "[UNCLEAR] - library name and purpose come from on-screen text and content summary, not a verbatim audio transcript"
- Before → After: A generic landing page becomes a cinematic 3D landing page, as in the VR headset site and the Kyoto temple scroll experience.
- Do: Ask: "Should this landing page use ThreeUI for cinematic 3D?" Option A: Yes, use ThreeUI for a cinematic 3D landing page in Three.js. Option B: Keep a flat landing page with no 3D. Default to Option A if the user has no preference.
- Guard: Do not add 3D to a page that must load fast on low-end devices without confirming it.

*Why:* ThreeUI gives an AI design a cinematic 3D feel instead of a flat template look.

**Tip 2 — Shader Lab for shader effects** · Evidence: Medium · Default + Confirm
- Creator says: "[UNCLEAR] - library name and purpose come from on-screen text and content summary, not a verbatim audio transcript"
- Before → After: A plain image or video becomes a shader-treated image or video with halftone or CRT effects, with code exported to an AI agent.
- Do: Ask: "Which shader effect should be stacked, and should it export to an AI agent?" Option A: Halftone or CRT effects stacked in Shader Lab, described as Photoshop for shaders. Option B: No shader effect. Default to Option A if the user has no preference.
- Guard: Do not stack so many effects that the image becomes unreadable.

*Why:* Shader Lab lets you stack shader effects and hand the code to an AI agent instead of hand-writing shaders.

### 2. Glass, transitions, and backgrounds

**Tip 3 — Glisse for iOS 26 Liquid Glass on the web** · Evidence: Medium · Default + Confirm
- Creator says: "[UNCLEAR] - library name and purpose come from on-screen text and content summary, not a verbatim audio transcript"
- Before → After: A flat panel becomes a glass-like refraction UI component, as in iOS 26 Liquid Glass for the web.
- Do: Ask: "Should this UI use Glisse for liquid glass?" Option A: Yes, use Glisse for glass-like refraction UI. Option B: Keep a flat panel with no glass. Default to Option A if the user has no preference.
- Guard: Do not use glass on text that must stay readable at small sizes.

*Why:* Glisse was created because existing glass packages were lacking, so it gives web glass that actually refracts.

**Tip 4 — GL Transitions for GPU transitions** · Evidence: Medium · Default + Confirm
- Creator says: "[UNCLEAR] - library name and purpose come from on-screen text and content summary, not a verbatim audio transcript"
- Before → After: A plain cut between app screens or slideshow slides becomes a GPU-powered transition from over 100 templates.
- Do: Ask: "Which transition template should be used, and for apps or a slideshow?" Option A: Pick one of the over 100 GPU-powered GL Transitions templates for apps or a slideshow. Option B: Keep a plain cut. Default to Option A if the user has no preference.
- Guard: Do not use a loud transition for every screen change. Use it where it earns attention.

*Why:* A GPU transition is an instant visual upgrade for apps and slideshows without custom transition code.

**Tip 5 — React Bits for animated backgrounds** · Evidence: High · Default + Confirm
- Creator says: "[UNCLEAR] - library name and purpose come from on-screen text and content summary, not a verbatim audio transcript"
- Before → After: A flat background becomes a copy-paste animated background from React Bits, noted as having 51.8k GitHub stars.
- Do: Ask: "Which animated background should be copied from React Bits?" Option A: Copy-paste one animated background from React Bits. Option B: Keep a flat background. Default to Option A if the user has no preference.
- Guard: Do not use an animated background that distracts from the main content.

*Why:* React Bits gives a quick animated background without building the animation from scratch.

## When things go wrong

| Situation | What to do |
|---|---|
| A heavy 3D landing page is suggested for a simple page that must load fast | Ask whether the page needs cinematic 3D, and offer the flat option before adding ThreeUI |
| A GitHub link or install command is requested | Say the links were not shown in the reel and the creator asks viewers to comment repos for the links, instead of inventing a URL |
| A star count for a library other than React Bits is requested | Say only React Bits was given as 51.8k GitHub stars in the reel, and do not invent a star count for the others |
| A glass effect makes small text hard to read | Remove glass from that text or raise contrast before keeping the effect |

## Output format

Use the Guide shape when walking someone through picking libraries.

```text
## Library Plan — [Project name]
### Steps
1. [Library]: [Effect to add]
2. [Library]: [Effect to add]
### Defaults I Assumed
- None, all library choices confirmed with the user
### Questions For You
- Which effect do you want: 3D, shader, glass, transition, or animated background?
```

## Verification

- [ ] Every library picked maps to one effect from the reel: 3D, shader, glass, transition, or animated background
- [ ] No GitHub URL, install command, or star count is invented, except React Bits at 51.8k stars
- [ ] Every Default + Confirm tip has a question with Option A and Option B from this reel

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.

## Examples

**Example 1 — Flat landing page**

Input:
```text
Before: My AI-generated landing page looks flat and generic, with a flat background and a plain cut between slides.
```

Output:
```text
After: Use ThreeUI for a cinematic 3D landing page, GL Transitions for a GPU-powered transition between slides, and React Bits for a copy-paste animated background.
Fix: Pick one library per effect, confirm each choice, and do not invent a GitHub link for any of them.
```

## Notes for future editors

- Source: Charles Liu — '10/10 niche GH libraries to unslop your AI designs (part 2)' (Facebook, 2026-11-20, https://www.facebook.com/share/r/1ELyVCbu3t/).
- Classification: Tip List (Standard). Transcript Quality: Medium.
- Tip count: 5
- Provenance flags: Spoken lines are [UNCLEAR] because no verbatim audio transcript was available in this view. No GitHub links shown. Human Only tips: None.
