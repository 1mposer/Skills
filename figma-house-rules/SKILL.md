---
name: figma-house-rules
description: House rules that keep a Figma file readable - edit the existing screen for a small change, mark a deprecated screen with a red outline and never delete it, keep one current set on a page, and give each section and frame a true name. Use before any agent creates, edits, moves, copies or deprecates a frame in Figma, and when writing a brief for an agent that will write to Figma.
---

# Figma house rules

Goal: the owner opens a page and sees at once which screens are current. A page with rows of near-copies is a failure, even when each copy is correct.

These rules apply to every write to Figma, with or without a design loop. They add to the `figma-use` skill; they do not replace it.

## 1. Look before you write

- List the page live: its sections, its frames and their names. Do not work from notes or memory.
- Find the frame that the request is about. If you cannot find it, ask; do not draw a new one.

## 2. A small change edits the existing screen

A small change is a change to a screen that exists: text, colour, spacing, order, one component, a theme.

- Edit the frame in place. Do not draw the screen again. Do not make a new copy of the set.
- Keep the "before" state in Figma's version history: save a named version before the edit. The canvas does not hold old versions.
- When the change touches many frames, edit all of them in the same section. The section stays one set.

## 3. When a copy is allowed

Make a copy only in these cases:

- The owner asked to see options side by side.
- A proposal round, where each proposer draws in its own section.
- A screen that does not exist yet.

After the owner rules, one set is current. Mark the others as deprecated in the same pass (rule 4). Do not leave two sets that both look current.

## 4. A deprecated screen gets a red outline

A screen that the owner removed, rejected or replaced:

- Keeps its place on the canvas. It is never deleted.
- Gets a red stroke on the frame: `#FF3B30`, outside, about 2% of the frame's width (8 on a 390-wide screen, 24 on a 1320-wide picture).
- Gets the name prefix `DEPRECATED · `, so an agent can tell too.

Mark only what the owner deprecated. A screen that you think is old stays as it is until he says so.

## 5. Order on the page

- Every frame is in a named section. No loose frames on the canvas.
- A section name says what it holds and for which version or round, for example `App Store 1.0.1 · build 15`. No default names such as `Frame 12` or `Section 3`.
- A frame name matches its content. When a headline or a position changes, rename the frame in the same edit.
- A new section goes below or to the right of the last one, with clear space. Sections never overlap.
- One page holds one topic. When a page has more than one current set, stop and ask the owner which one is current.

## 6. Never without the owner's yes

- Delete a frame, a section or a page.
- Move or restyle a set that he approved.
- Detach or rewrite a shared component or a variable.

## Brief for an agent that writes to Figma

Every brief has these lines:

1. The file key, the page, and the node IDs of the frames to change.
2. "Edit these frames in place. Make no new copy of a screen or a set."
3. What to mark as deprecated, if anything, with rule 4.
4. What to report: the node IDs changed, the names before and after, and one screenshot of each changed frame.
