# Henry Ateliê — shared agent instructions

These instructions apply to Codex and other agents that support the Agent Instructions convention.

## Project purpose
Build and maintain Henry Ateliê, focused on perfume packaging and 3D assets: animal-shaped bottle caps, bottle components, functional fits, realistic presentation, and preparation for 3D printing or manufacturing. Preserve the existing product scope and architecture; do not replace the application stack or redesign unrelated areas.

## Existing specialized skills
Before 3D work, inspect and use the applicable project skills in `.agents/skills/`: blender-director, blender-modeler, prop-artist, sculpting, hard-surface, realistic-style, asset-optimization, and qa-review. These existing skills are project assets; do not overwrite or remove them when updating other tooling.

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
