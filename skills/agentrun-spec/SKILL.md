---
name: agentrun-spec
description: Convert a rough list of tasks/features the user wants done into a spec file in the format agentrun (the parallel AI coding agent orchestrator at /home/ernie/agent-orchestrator) expects. Use when the user gives a batch of work and wants it shaped for autonomous parallel execution. Triggers include "build me an agentrun spec", "make this into an orchestrator spec", "turn this list into a spec file", "format this for agentrun".
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# agentrun-spec

Convert a free-form list of requirements into a spec file that `agentrun` (the orchestrator at `/home/ernie/agent-orchestrator`) can parse and dispatch to parallel agents.

## What agentrun expects

agentrun loads tasks via `agentrun/tasks.py`. For a `.md` file:

- The file is split on lines containing only `---` (Markdown horizontal rules).
- Sections whose first heading is `## Feature ...` are **tasks** — one parallel agent per section.
- All other sections become **shared context** that gets appended to every task's prompt.
- If no `## Feature` sections exist, every `---`-delimited section becomes its own task.

Each task's `description` is the full text of its `## Feature` section + the shared context, separated by `---`. That description is dropped verbatim into the agent prompt as `Feature: {description}`.

agentrun runs each task on its own git worktree + branch (`agent/<slug>`), in parallel up to `--parallel N`. Branches merge separately or together depending on flags. This means **two tasks editing the same files will conflict on merge.**

## Your job when invoked

1. **Gather the requirements.** Read what the user wants done. If they pointed at a folder/spec doc/design prototype, read it. If they gave a bullet list, work from that. Ask clarifying questions only when something is genuinely ambiguous — don't ask for things you can decide.

2. **Audit the repo for context** the agents will need. The agents land cold on a worktree with no conversation history. Anything they need to know (file paths, conventions, do-NOT rules, API endpoints, port numbers, framework versions) must be in the spec or derivable from `CLAUDE.md`. Read `CLAUDE.md` if it exists.

3. **Split the work into parallel-safe features.** This is the core judgment call:
   - Each `## Feature` becomes one agent on its own branch.
   - Two features that touch the same file will create merge conflicts. Either combine them into one feature, or sequence them across two agentrun invocations.
   - Features should be roughly equal in size (15–45 min of agent work each).
   - If the work has a foundation that everything else depends on (deps install, shared chrome, global config), surface this. Recommend a **two-pass run**: pass 1 = foundation only, merge, then pass 2 = parallel feature ports.

4. **Identify shared context.** Anything every agent needs — design tokens, color palette, naming conventions, hard constraints, file-path maps, "do NOT" rules — goes in a top section *without* a `## Feature` heading. agentrun will append this to every task automatically.

5. **Write the spec file.** Location: the project root by default, named for the batch (e.g. `agentrun-new-design.md`). Confirm the path with the user if unsure.

6. **Print the exact `agentrun` command** to run the spec, with sensible flags for the situation. Do NOT invoke `agentrun` yourself — leave that to the user.

## Spec file format

Write the file using this exact structure:

```markdown
# <Title> — agentrun spec

<one-paragraph summary of what this batch accomplishes>

---

## Shared Context

<everything every agent needs to know — repo conventions, file paths, design tokens,
hard constraints, "do NOT" rules, framework versions, API base URL, ports, etc.>

### Hard constraints
- <constraint 1>
- <constraint 2>

### File paths
- <key path 1> — <what's there>

### Conventions
- <convention 1>

---

## Feature: <human-readable feature name>

**Goal:** <1-2 sentences>

**Files to touch:**
- `path/to/file.jsx` — <what changes>

**Acceptance criteria:**
1. <observable thing>
2. <observable thing>

**Notes:** <anything else this agent specifically needs that isn't in shared context>

---

## Feature: <next feature>

...

---
```

### Format rules

- Every `---` MUST be on its own line with no surrounding text. Use Markdown horizontal rules consistently.
- Every task heading MUST start with `## Feature` (exact case, exact spelling). agentrun's regex is `^## Feature\b`.
- Slug names are derived from the heading text via `slugify()` — lowercase, hyphens, max 50 chars. Pick headings that produce sensible branch names (`agent/<slug>`).
- Each `## Feature` description should be **self-contained enough to act on**. Assume the agent reads only its own description + the shared context, nothing else.
- Keep each feature focused. If a feature has more than ~8 acceptance criteria or touches >10 files, split it.
- Don't put `## Feature` headings inside the shared context section.

## Walking-away checklist

Before handing the spec back, verify:

- [ ] No two features edit the same file (unless the conflict is trivial and the user accepts it).
- [ ] Shared context contains everything an agent needs that isn't in `CLAUDE.md`.
- [ ] Each feature has explicit, observable acceptance criteria — not "make it look good".
- [ ] Hard constraints (no host npm, no `.env` reads, no `docker-compose.yml` edits, ports, auto-deploy warnings, etc.) are present.
- [ ] If the user said "walk away" — branches merge cleanly. Recommend `--auto-merge` only when conflicts are impossible by construction.
- [ ] Foundation work (deps, shared chrome, global config) is either its own feature in a first pass, or absent because the batch genuinely has no foundation.

## Recommended agentrun commands

After writing the spec, print the command the user should run. Defaults to suggest:

```bash
# Plan-first (review before implementing — safest for big batches)
agentrun <spec-file> /home/ernie/code/python/altlist.git/main \
  --backend claude --model opus --plan-first --parallel 4 --no-pr --no-test

# Implement + auto-merge passing branches (walk-away mode)
agentrun <spec-file> /home/ernie/code/python/altlist.git/main \
  --backend claude --model opus --parallel 4 --no-pr --no-test --verify --auto-merge

# Single-feature spec
agentrun <spec-file> /home/ernie/code/python/altlist.git/main \
  --backend claude --model opus --no-pr --no-test
```

Pick the recommendation based on what the user asked for:
- "walk away" / "all in one go" → `--verify --auto-merge`
- "review first" / "let me see the plans" → `--plan-first`
- "quick" / "just do it" → minimal flags, no verify

## When the user wants a foundation-first two-pass run

Produce **two spec files**, not one. Name them clearly:

- `agentrun-<batch>-pass1-foundation.md` — single `## Feature` for everything the other agents will depend on (deps install, shared chrome, global styles, route table changes, context providers).
- `agentrun-<batch>-pass2-features.md` — parallel `## Feature` sections for everything that consumes the foundation.

Tell the user: run pass 1, wait for it to merge to `main`, then run pass 2.

## What NOT to do

- Do NOT invoke `agentrun` yourself. The user runs it.
- Do NOT create directories or files in the project root other than the spec file(s).
- Do NOT inline code samples in the spec unless they're tiny and essential — agents read the codebase themselves.
- Do NOT add tasks that weren't in the user's request. If you think something is missing, ask, don't assume.
- Do NOT use `##` headings inside the shared context that look like `## Feature ...` — agentrun will misclassify them.
- Do NOT forget the `---` delimiters between every section.
