---
name: web-consistency-audit
description: Read-only audit that finds where a website disagrees with itself or with its design file, in code and in look. It compares page with page, light mode with dark mode, desktop with phone, and the built site with the Figma frames, and it checks the source for off-palette colours, unused tokens, duplicated code and drifted copies. Use when Yaas asks to audit, review or check a website, portfolio or web app for consistency, uniformity, look and feel, or a match with the design, or asks whether the pages or the modes agree. It reports findings and never edits. For the taste rules themselves, or to build or restyle a page, use web-taste.
---

# Web consistency audit

This skill finds disagreement. It does not judge taste and it does not fix. The rules for a good page are in the `web-taste` skill. Load `web-taste` first and audit against it. Do not copy its rules into the report.

**Read-only.** Change no site file, no design file and no skill. If a check needs a saved setting in the browser, put it back afterwards. Fixes are a separate session.

## Steps

1. **Scope.** List the pages, the colour modes, the screen sizes and the design file. Find the reviews that exist for this site and do not repeat them. Cite them.
2. **One palette.** Run `python3 scripts/check-site-palette.py <site folder>` from this skill's folder. Decide the expected result before the run. The script prints three lists:
   - colours that are not in the palette, which is a failure
   - palette colours repeated as raw values outside the palette file
   - tokens that nothing reads

   Read each flagged line before you report it. Text such as `#123` or a link target such as `#facade` has the shape of a hex colour. The script cannot see `hsl()`, `oklch()` or named colours, a palette that is not written as hex custom properties, or colours that code builds at run time. Check those by hand. Do not add the script to the site's build. Making it pass is a fix.
3. **Tokens against the design file.** Compare token names and values with the design file's variables. List what one side has and the other does not. List raw values that should be tokens: font sizes, durations, easing curves, radii.
4. **Duplicates and unused parts.** List constants, markup and setup code that exist in more than one place. List classes, data attributes and imports that nothing uses. Check naming: one spelling and one pattern per kind of thing.
5. **Copies.** If the site holds copied code, diff each copy against its source. Do not trust a note that says "unchanged".
6. **Screen matrix.** Capture every page in every mode at every size. At the least, use one desktop size and one phone size. Compare page with page, mode with mode, and each with its design frame.
7. **Behaviour.** Switch the mode and record which parts change at once and which parts fade. Press Tab through the page. On the phone size, use every control and measure its tap size.
8. **Checks.** Run the site's own test and type check. Read their settings and name the files they do not cover.
9. **Report.** Write one file, in the format below.

## Traps

Each of these produced a wrong reading in a real audit.

- **Hidden browser pane.** A hidden pane freezes transitions and delays canvas drawing. If the pane is hidden, mark all motion and timing as not verified. A canvas that looks empty in a screenshot can already hold its drawing. Read the canvas pixels before you report it.
- **Entrance animation.** A page can hide its content until an intro ends. Wait, then capture. A black capture is not a finding.
- **Saved state.** A saved colour mode or a "seen" flag changes what loads. Set the state on purpose before each capture.
- **Focus rings.** A scripted `focus()` call shows no ring and proves nothing. Use real Tab key presses and a screenshot. If that is not possible, report what the CSS says and tag the ring colour as not seen.
- **Token counts.** Match `var(--name)` exactly. A plain text search counts `--card-gap` as a use of `--card`. The script does this correctly.
- **Old design exports.** Exported images of the design go stale. State their date, or take one fresh screenshot of the design file to learn which side is current.
- **By-design differences.** Two pages can differ on purpose, such as a label style per layout. Check the design file before you call a difference a defect.

## Report format

Write one Markdown file where the owner can open it. Use Simplified Technical English.

- Line one states the purpose and says that the audit changed nothing.
- **Result in short.** What is in good order, then the few findings that matter most.
- **Look and feel**, then **Code.** Give each finding an ID, a file and line where one exists, and one tag:
  - **verified**: you read both sides, ran a check or measured it in the browser
  - **judgement**: your reading of the look
- Explain code findings in plain words. Do not expect the owner to read the code.
- **Decisions.** Where the site and the design file disagree and neither is wrong, do not pick a side. List the question for the owner.
- **Not verified.** Name every check that you could not do.
- **Follow-ups.** List the fixes. Do none of them.
