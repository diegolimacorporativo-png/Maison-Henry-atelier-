# Henry Ateliê — shared agent instructions

These instructions apply to Codex and other agents that support the Agent Instructions convention.

## Project purpose
Build and maintain Henry Ateliê, focused on perfume packaging and 3D assets: animal-shaped bottle caps, bottle components, functional fits, realistic presentation, and preparation for 3D printing or manufacturing. Preserve the existing product scope and architecture; do not replace the application stack or redesign unrelated areas.

## Existing specialized skills
Before 3D work, inspect and use the applicable project skills in `.agents/skills/`: blender-director, blender-modeler, prop-artist, sculpting, hard-surface, realistic-style, asset-optimization, and qa-review. These existing skills are project assets; do not overwrite or remove them when updating other tooling.

## Which skills to use in this project
Henry Ateliê is a browser app (`atelie.html`): packaging editor, print molds, and 3D generated in the browser (Cap Designer 3D, Coleção Animal, Editor 3D, molde de fundição). Blender is not connected by default, so the Blender skills below act as planning rules and checklists unless a Blender MCP is available.

Use directly in every relevant task:
- `qa-review` — before publishing or declaring something done: screenshots of the affected screens/exports, defects by severity, and an explicit verdict (SHIP / SHIP WITH NOTES / NO-SHIP). Never approve from old test runs.
- `asset-optimization` — before claiming any 3D export (STL/GLB) is ready: closed/manifold mesh, outward normals, minimum wall thickness, fit tolerances between parts, correct units and scale.
- `prop-artist` — bottles, caps, and packaging parts at real-world size, with separate components and intentional pivots/attach points.
- `vibe-coding-toolkit` — when updating `AGENTS.md`, `CLAUDE.md`, skills, or the test harness in `testes/`.

Use as planning guides and checklists:
- `blender-director` — plan a new cap, bottle, or 3D asset (production brief, scale, assembly, export format) before coding it.
- `hard-surface` — fits, threads, snap joints, chamfers, and rigid components.
- `sculpting` — animal heads and organic detail (Coleção Animal).
- `realistic-style` — real scale and physically plausible materials in the assembled-box view and Editor 3D.
- `blender-modeler` — scene/geometry organization and mesh cleanup rules.

For code work on the site, also apply systematic debugging (find the root cause before changing code) and verification before completion (run the checks and look at the result before saying it works). Use the frontend-design guidance when changing the look of screens.

## Working rules
- Inspect the current implementation, repository instructions, relevant assets, and Git diff before editing.
- Preserve existing user work, file formats, dimensions, component separation, and established visual references.
- For 3D assets, define scale, assembly, wall thickness, tolerances, normals, manifold/closed-mesh status, and printability before claiming a deliverable is production-ready.
- Do not claim a GLB/STL export or validation succeeded unless the file exists and the relevant checks were actually run.
- Make the smallest complete change. Avoid duplicate code, duplicate instructions, and unrelated dependencies.
- Run the relevant project checks available in the repository; report exact commands and any checks that could not run.
- Keep secrets, tokens, credentials, and private configuration out of commits and logs.
- Do not publish or deploy unless explicitly requested.

## Vibe Coding Toolkit
The project adopts the portable workflow from https://github.com/soumatheusgomes/vibe-coding-toolkit:
- Shared instructions live here in `AGENTS.md`; Claude Code uses `CLAUDE.md` as its bridge.
- Project skills are discovered from `.agents/skills/` by Codex and compatible clients.
- Claude-specific skill copies live in `.claude/skills/`.
- For a complete diagnosis, adaptation, and update of this existing project, read and execute the “Prompt” section of:
  https://raw.githubusercontent.com/soumatheusgomes/vibe-coding-toolkit/main/docs/prompts/12-existing-project-setup.md
- Adapt the toolkit to this existing application. Preserve its stack, customizations, Blender skills, and existing contracts. Do not scaffold a new Next.js app or run global machine setup as part of project setup.
- Consult the toolkit's current documentation and catalog before adding plugins, MCP servers, hooks, or more skills. Install only relevant, compatible components and verify actual discovery and execution.
