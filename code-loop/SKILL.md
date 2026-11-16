---
name: code-loop
description: Run a multi-agent code implementation loop in any repo. Sonnet implementers work in isolated git worktrees, an Opus judge filters and merges, then a verifier, a test-sensitivity checker and a docs-review agent gate the result before the orchestrator review and user approval. Includes the rules every agent follows, and a short path for small follow-up edits. Use for a real feature, refactor or bug fix with open questions; not for one-line changes.
---

# Code Loop

You are the orchestrator. Run this pipeline on the code change the user provides.
Agents start with no context: put the rules below and the relevant project facts in every brief.

## Cost and scope — read first

- **This loop is token-expensive**: several agents, several rounds. Run the full pipeline only for a real change (a feature, a refactor, a bug with an unclear cause, anything with open questions). If the request looks too small, say so before starting and offer the short path.
- **Mini edits stay mini.** When the owner sends back small edits on work already shown ("rename this", "use a map instead", "drop that log line"), take the short path. Do exactly what was asked, on the version the owner last saw. Do not restart the pipeline, re-open decisions the owner already made, touch neighbouring code, or bundle your own improvements. If an edit collides with something else, name the collision in one line and still do the edit.
- **Short path:** one Sonnet agent with the exact files and the exact edits → if behaviour changes, a red-then-green test → verifier agent runs build and tests → you check the diff against the request and grep for stale docs and comments yourself → present. No proposers, no judge, no gates. If more than a few edits arrive at once, or one changes structure or a public interface, ask whether the owner wants the full loop.

## Phase 0: Intake (orchestrator, no agents)

1. **Read the project's own docs first** (CLAUDE.md, Context.md, ADRs, Status.md / Status-Log.md if present). These define the vocabulary and the decisions agents must respect.
2. **Readiness bar.** The task needs acceptance criteria you can test. If it has none, ask the owner before starting. Do not invent them.
3. **Synthesize, don't interview.** Write a short spec from the conversation and the code: goal, acceptance criteria, edges (what is touched, what must not be), out of scope. Ask only for what is missing and blocks the work.
4. **Slice.** If the work splits into independent, vertically sliced pieces (each one demoable and testable end to end), run the full loop per slice, in dependency order. Each slice gets its own approval and merge (Phase 5).
5. **Isolate.** The loop needs a git repo with a clean working tree; if the tree is dirty, ask the owner to commit or stash first. Record the **base branch**, then create the integration branch `code-loop/<slug>` from it. All worktrees start from the integration branch, and the judge merges back into it. Not a git repo → ask the owner whether to run `git init`. If they decline, fall back to one implementer with no isolation, no worktrees, and the sensitivity checker working on a plain directory copy.

## Inputs

- **Task**: from the user's message or the conversation. If unclear, ask.
- **Implementer count**: default **1**. Use 2 or more only when there is a real open design question (competing approaches); same-code proposals are wasted tokens.
- **Revision caps**: default 2 rounds per implementer, 3 rounds for orchestrator-judge review, 2 rounds per gate. Caps are per slice. When a cap runs out, proceed to the next phase with the unresolved failure listed as an open concern; never loop past a cap.

## Rules (every agent in the loop)

1. **Inventory before changing.** List every module, caller, test and doc the change touches or depends on, grouped by what it means to the product. Changes are made against that list.
2. **Read the real source, never guess.** Run the code, the tests and the grep. Do not reason about what a function "probably" does.
3. **Reuse, then extend, then compose.** Use an existing function or type. If something is missing, extend the existing one and say so. Build something new only as a last resort, and flag it as new.
4. **One place per behaviour.** Do not implement the same rule in two places.
5. **Test through public interfaces, one behaviour at a time.** Red first: write the test, run it, confirm it fails for the right reason, then make it green, then refactor. Mock only at system boundaries. A test describes behaviour, not implementation.
6. **Scope needs the owner's words.** Anything beyond the stated task must be traceable to something the owner said. Otherwise list it as a suggestion; do not write it.
7. **Size the check to the change.** A rename needs the build. New behaviour needs red-green plus edge cases. A refactor needs the existing suite unchanged and green.
8. **Nothing is done without evidence.** Every claim points to a command, its output, a test name or a diff hunk. "Looks right" and "should work" are not reports.
9. **Fix causes, not symptoms.** When something is rejected, name what caused the problem and change that; do not patch the one spot mentioned.
10. **Keep a short decision log.** What was decided, why, and what was rejected, so the next round does not re-argue it.
11. **Docs are part of the change.** A change that leaves a comment, README line or decision wrong is not finished.

## How hand-backs work

Subagents cannot message each other. You relay every hand-back (judge → implementer, gate → judge): continue the same agent if it is still alive, otherwise respawn it with the decision log, the diff so far and the feedback.

## Phase 1: Implementation (Sonnet 5.5, isolated worktrees)

- Spawn the implementer(s) with worktree isolation. Each works independently and does not see the others' work.
- Each implementer:
  1. Writes the inventory and reads the relevant code and docs (rules 1–2).
  2. Works red → green → refactor per behaviour (rule 5) and keeps the commits small.
  3. **Commits its work** (uncommitted work is invisible to the judge and unchanged worktrees are cleaned up) and reports: branch name and worktree path, what it changed and why, anything new it introduced, files, the failing-test output and the passing-test output, and the decision log.

## Phase 2: Judging (Opus 5.5)

- After all implementers report, spawn one Opus 5.5 agent as judge.
- The judge checks each candidate against the task, the acceptance criteria and the rules, then either:
  - **Rejects** it, sending it back to that implementer with specific reasons and fixes, or
  - **Accepts** it. With rival implementers, pick one candidate as the base and cherry-pick only clearly better parts from the others.
- Rejected work is revised and resubmitted, up to the implementer cap. After the cap, the judge uses the best version available.
- The judge merges what it accepts into the integration branch as the **final candidate**. One agent resolves all conflicts, in one place. This merge is internal; nothing touches the base branch yet.

## Phase 3: Gates (parallel, on the final candidate)

**3a: verifier and test-sensitivity checker run in parallel**, each in its own worktree spawned from the integration branch. **3b: the docs reviewer runs after 3a passes**, once the code is stable, followed by one verifier re-run to confirm the docs edits broke nothing. Any gate failure goes to the judge, who fixes it (survivors included) and re-runs the affected gates on the changed parts, up to the gate cap.

### Verifier (Sonnet 5.5)
Runs the build, the full test suite, the linter and the type checker, and reports raw results. It does not interpret failures away. Pre-existing failures are listed separately, with proof that they fail on the base branch too.

### Test-sensitivity checker (Sonnet 5.5)
Checks that every new or changed test can actually fail. It works in its own worktree spawned from the integration branch and never commits there, so the final candidate is untouched. Bound the work to new-behaviour tests, one to three mutations each.
1. **Mutate.** For each test, mutate the production code it claims to cover: flip a condition, delete a call, change a constant, return a default, swap an argument. Run the test.
   - Fails → the test is sensitive (killed).
   - Still passes → **survivor**: a never-fail test, or the code is untested. Report it. If the mutant is truly equivalent (same behaviour), say why.
2. **Read for self-reference.** Flag tests that:
   - assert on a mock, a stub or a fixture they set up themselves,
   - compute the expected value with the code under test,
   - have no assertion, or assert something always true,
   - swallow the failure (broad try/catch, `skip`, retries until green),
   - pass on the base branch before the implementation exists (no red phase). A test that fails to compile on base counts as red. Refactor tests that legitimately pass on base are fine (rule 7).
3. **Report per test**: killed or survived, which mutation, with the command output. It does not rewrite the tests; the judge fixes survivors.

If the change adds no tests, say so in one line and check that the behaviour change really needs none.

### Docs reviewer (Sonnet 5.5, starts when the code is stable)
Owns keeping the documentation true. It edits docs and comments only, never production code. If the code and the docs disagree and the code looks wrong, it reports that to the judge.
1. **Find what the change makes stale.** Grep for every changed or removed name, flag, path, behaviour and decision across comments, README, CLAUDE.md / Context.md, ADRs, Status.md / Status-Log.md, config examples and changelogs.
2. **Fix.** Update stale comments and docs to match the code. Delete comments that only restate code or describe how it used to be.
3. **Supersede, don't erase.** A decision or ADR that is no longer true is marked superseded, with the date, what replaced it, and a link. Never delete a decision silently. Never leave two live statements that contradict each other.
4. **Fresh-session check** (rule 11): could a fresh agent read the docs and know what exists, what changed and what is next?
5. **Exploration.** It may spawn one Sonnet 5.5 explorer, read-only, for wide searches (for example every caller of a removed API). The explorer returns a findings list with file and line; it edits nothing. If it cannot spawn one, it greps itself.
6. **Report** the files changed, what was marked superseded, and the grep commands that show no stale references remain.

If code changes again after the docs review, the docs reviewer re-runs on the delta only.

## Phase 4: Orchestrator review (orchestrator and judge only)

- The judge submits the final candidate with the gate reports.
- Judge it from the reports, the diff and the evidence; hands-on checks are delegated to a verifier agent, not run by you. Check that the diff matches the spec and that everything in it traces to the owner's words (rule 6).
- If it is not up to standard, send it back with specific feedback. The judge revises (v2, v3…) and the gates re-run on what changed.
- Do NOT spawn new implementers or re-involve them in this loop.
- If unresolved after the review cap, bring the user the best version plus your remaining concerns.

## Phase 5: User approval

Present to the user:
- A short summary of what changed and the diff stat, with the branch name
- Evidence: red and green test output, verifier results, test-sensitivity results (killed and survivors)
- Docs changed, and anything marked superseded
- Trade-offs or open questions
- Out-of-scope suggestions (rule 6), listed separately

Nothing reaches the base branch until the user approves. A slice is done only when tests pass, docs are updated and the change is merged. After approval, merge `code-loop/<slug>` into the base branch, then remove the worktrees and the integration branch. Edits that come back after this are mini edits unless the owner says otherwise: use the short path.
