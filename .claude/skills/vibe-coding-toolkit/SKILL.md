---
name: vibe-coding-toolkit
description: Apply and maintain the Vibe Coding Toolkit workflow in this existing repository. Use when configuring AI-agent instructions, skills, quality gates, project context, or when asked to review/update the development harness.
---

# Vibe Coding Toolkit — project adoption

Source: https://github.com/soumatheusgomes/vibe-coding-toolkit

When asked to set up, update, or audit this project's AI-development workflow:

1. Read the root `AGENTS.md`, `CLAUDE.md`, and existing skills before changing anything.
2. Read the upstream existing-project setup prompt at:
   https://raw.githubusercontent.com/soumatheusgomes/vibe-coding-toolkit/main/docs/prompts/12-existing-project-setup.md
3. Execute the full “Prompt” section against this repository, not a new scaffold. Start with diagnosis and the required brainstorming/design stages; continue through the approved implementation and verification.
4. Preserve the current application stack, repository history, local changes, and all existing Blender skills. Reuse equivalent working tools rather than installing duplicates.
5. Check the toolkit's current catalog and official documentation. Record each component as installed, updated, reused, not applicable (with reason), or blocked (with a resume condition).
6. Do not run machine-wide setup, add paid services, change providers, expose secrets, publish, or deploy unless separately authorized.
7. Verify client discovery separately: an on-disk skill is not proof that the agent loaded or executed it. Report the exact files changed, checks run, results, and remaining limitations.

Keep changes incremental and update the shared instructions when project conventions change.
