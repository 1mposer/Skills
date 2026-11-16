---
name: code-loop
description: Code implementation workflow for any repo, in two modes. Lean mode (default, no sub-agents) runs plan, slice, spec, red-green and docs in the main session. The full loop (many agents) is used only with the user's permission, which you must ask for when the task is complex enough: Sonnet implementers in git worktrees, an Opus judge, then a verifier, a test-sensitivity checker and a docs reviewer, then orchestrator review and user approval. Use for any feature, refactor or bug fix.
---

# Code Loop

Plan → Spec → Red-Green → Document. That is the spine of every change. Lean mode runs it yourself; the full loop runs it with many agents.

## Modes and permission

- **Lean mode is the default.** You do the work in the main session, with no sub-agents.
- **The full loop is token-expensive and needs the user's permission.** Never start it on your own. Judge the complexity yourself (below); if the task qualifies, stop, say why in a few lines, give the cost (roughly how many agents and rounds), and ask the user before spawning anything. Ask with AskUserQuestion when available; otherwise ask in plain text and wait. No answer means Lean mode.
  - The user explicitly asking for the full or multi-agent loop counts as permission. Invoking this skill, naming it ("code loop") or saying "do it properly" does not.
  - A "no" means stay in Lean mode. Do not ask again for this task; if it gets harder, report the difficulty and continue lean unless the user raises it. A "yes" covers only the slices named in your question; ask again for anything else.
- **Complexity signals** (any one is enough to ask): a real open design question or competing approaches; a bug whose cause is unclear; a change to a public interface or one that spans several modules; high-risk areas (data, auth, migrations, concurrency); several slices in a dependency chain; Lean mode failing the same step twice.
- **Not signals on their own:** a large diff, a long task, a boring refactor. If it is big but well understood, stay lean.
- **Mid-task escalation.** If a Lean task turns complex halfway, pause, tell the user what changed, and ask. Do not escalate silently.

## Conventions (both modes)

**File roles** (use what the project has; create only what the user wants):
- **CLAUDE.md / Context.md**: what exists and works; the stable reference. Read this first.
- **Status.md**: the current landmark, where the implementation stands right now, including what is mid-flight and how it got there. Stays a clean current-state summary and links to the log at the bottom.
- **Status-Log.md**: child of Status.md; the detailed edit history.
- ADRs: decisions and their status.

**Plan.** Classify the work first: *new code* or *refactor*. Then ask two questions:
1. **Cross-contamination risk?** Does it touch other parts of the codebase? If yes, propose a branch and suggest its name.
2. **Can it be sliced?** Into smaller, independent, vertical pieces (each demoable and testable end to end)? If yes, slice it, and work slice by slice in dependency order. Do not move to the next slice until the current one is green and documented.

**Spec, per slice.** Write it from the conversation and the code; do not interview.
- Goal and acceptance criteria you can test. If there are none, ask the owner before starting; do not invent them.
- **Edges and constraints:** what the slice touches, what it must not touch, what it must respect.
- **Red-green plan:** what the failing test looks like and what passing looks like.
- Out of scope.

**Slice checklist.** ☐ Implement ☐ Red tests, written and confirmed to fail for the right reason ☐ Green ☐ Documentation (Status.md and Status-Log.md, or the project's equivalents, updated).

**Fresh-session check.** Before closing any slice ask: *Is everything documented such that a fresh agent spawned in would know exactly what happened and what to do next?* If not, the slice is not done, regardless of green tests.

**Done** means tests pass, documentation is updated and the change is merged back. Green but unmerged is not done.

## Rules (both modes; in the full loop, put them in every agent brief)

1. **Inventory before changing.** List every module, caller, test and doc the change touches or depends on, grouped by what it means to the product.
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

## Lean mode

Per slice: red → green → refactor → docs, then the fresh-session check. If you made a branch, merge it back only with the owner's OK. Show the plan and the spec before coding when the change is more than a few lines.

**Mini edits stay mini.** When the owner sends small edits on work already shown ("rename this", "use a map instead", "drop that log line"), do exactly what was asked, on the version the owner last saw. If behaviour changes, a red-then-green test; run the build and tests; check the diff against the request; grep for stale docs and comments. Do not restart the process, re-open decisions the owner already made, touch neighbouring code, or bundle your own improvements. If an edit collides with something else, name the collision in one line and still do the edit. If a batch of edits is large or one changes structure or a public interface, check the complexity signals.

## Full loop (only with the user's permission)

You are the orchestrator. Agents start with no context: put the Rules and the relevant project facts in every brief.

### Inputs
- **Task**: from the user's message or the conversation. If unclear, ask.
- **Implementer count**: default **1**. Use 2 or more only for a real open design question (competing approaches); same-code proposals are wasted tokens.
- **Revision caps**: 2 rounds per implementer, 3 rounds for orchestrator-judge review, 2 rounds per gate. Caps are per slice. When a cap runs out, proceed to the next phase with the unresolved failure listed as an open concern; never loop past a cap.

### Phase 0: Isolate (orchestrator, no agents)
Plan and spec are done as in the Conventions. Then:
- The loop needs a git repo with a clean working tree; if the tree is dirty, ask the owner to commit or stash first.
- Record the **base branch**, then create the integration branch `code-loop/<slug>` from it. All worktrees start from the integration branch, and the judge merges back into it.
- Not a git repo → ask the owner whether to run `git init`. If they decline, fall back to one implementer with no isolation, no worktrees, and the sensitivity checker working on a plain directory copy.

### How hand-backs work
Subagents cannot message each other. You relay every hand-back (judge → implementer, gate → judge): continue the same agent if it is still alive, otherwise respawn it with the decision log, the diff so far and the feedback.

### Phase 1: Implementation (Sonnet 5.5, isolated worktrees)
- Spawn the implementer(s) with worktree isolation. Each works independently and does not see the others' work.
- Each implementer:
  1. Writes the inventory and reads the relevant code and docs (rules 1–2).
  2. Works red → green → refactor per behaviour (rule 5) and keeps the commits small.
  3. **Commits its work** (uncommitted work is invisible to the judge and unchanged worktrees are cleaned up) and reports: branch name and worktree path, what it changed and why, anything new it introduced, files, the failing-test output and the passing-test output, and the decision log.

### Phase 2: Judging (Opus 5.5)
- After all implementers report, spawn one Opus 5.5 agent as judge.
- The judge checks each candidate against the task, the acceptance criteria and the rules, then either:
  - **Rejects** it, sending it back to that implementer with specific reasons and fixes, or
  - **Accepts** it. With rival implementers, pick one candidate as the base and cherry-pick only clearly better parts from the others.
- Rejected work is revised and resubmitted, up to the implementer cap. After the cap, the judge uses the best version available.
- The judge merges what it accepts into the integration branch as the **final candidate**. One agent resolves all conflicts, in one place. This merge is internal; nothing touches the base branch yet.

### Phase 3: Gates
**3a: the verifier and the test-sensitivity checker run in parallel**, each in its own worktree spawned from the integration branch. **3b: the docs reviewer runs after 3a passes**, once the code is stable, followed by one verifier re-run to confirm the docs edits broke nothing. Any gate failure goes to the judge, who fixes it (survivors included) and re-runs the affected gates on the changed parts, up to the gate cap.

**Verifier (Sonnet 5.5).** Runs the build, the full test suite, the linter and the type checker, and reports raw results. It does not interpret failures away. Pre-existing failures are listed separately, with proof that they fail on the base branch too.

**Test-sensitivity checker (Sonnet 5.5).** Checks that every new or changed test can actually fail. It works in its own worktree spawned from the integration branch and never commits there, so the final candidate is untouched. Bound the work to new-behaviour tests, one to three mutations each.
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

**Docs reviewer (Sonnet 5.5).** Owns keeping the documentation true. It edits docs and comments only, never production code. If the code and the docs disagree and the code looks wrong, it reports that to the judge.
1. **Find what the change makes stale.** Grep for every changed or removed name, flag, path, behaviour and decision across comments, README, CLAUDE.md / Context.md, ADRs, Status.md / Status-Log.md, config examples and changelogs.
2. **Fix.** Update stale comments and docs to match the code. Delete comments that only restate code or describe how it used to be. Keep Status.md as the clean current state and put the detail in Status-Log.md.
3. **Supersede, don't erase.** A decision or ADR that is no longer true is marked superseded, with the date, what replaced it, and a link. Never delete a decision silently. Never leave two live statements that contradict each other.
4. **Fresh-session check** (see Conventions): could a fresh agent read the docs and know what exists, what changed and what is next?
5. **Exploration.** It may spawn one Sonnet 5.5 explorer, read-only, for wide searches (for example every caller of a removed API). The explorer returns a findings list with file and line; it edits nothing. If it cannot spawn one, it greps itself.
6. **Report** the files changed, what was marked superseded, and the grep commands that show no stale references remain.

If code changes again after the docs review, the docs reviewer re-runs on the delta only.

### Phase 4: Orchestrator review (orchestrator and judge only)
- The judge submits the final candidate with the gate reports.
- Judge it from the reports, the diff and the evidence; hands-on checks are delegated to a verifier agent, not run by you. Check that the diff matches the spec and that everything in it traces to the owner's words (rule 6).
- If it is not up to standard, send it back with specific feedback. The judge revises (v2, v3…) and the gates re-run on what changed.
- Do NOT spawn new implementers or re-involve them in this loop.
- If unresolved after the review cap, bring the user the best version plus your remaining concerns.

### Phase 5: User approval
Present to the user:
- A short summary of what changed and the diff stat, with the branch name
- Evidence: red and green test output, verifier results, test-sensitivity results (killed and survivors)
- Docs changed, and anything marked superseded
- Trade-offs or open questions
- Out-of-scope suggestions (rule 6), listed separately

Nothing reaches the base branch until the user approves. After approval, merge `code-loop/<slug>` into the base branch, then remove the worktrees and the integration branch. With several slices, each slice gets its own approval and merge. Edits that come back after this are mini edits: use Lean mode.
