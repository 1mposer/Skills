---
name: app-store-connect
description: Prepare and submit an iOS app version in App Store Connect - store pictures, "What's New", review notes, the build on the version, and the work order for the agent that drives the browser. Use when a session prepares an App Store submission or an update, writes or checks store text or screenshots, attaches a build to a version, reads a review status, or hands App Store Connect work to another agent or machine.
---

# App Store Connect

Goal: a version page that is correct when the owner presses "Add for Review", with no step done on a guess.

## Who does what

- The owner signs in. An agent never types a password or a code.
- The owner presses "Add for Review", "Submit for Review" and "Release". An agent presses one of them only on the owner's own word, given in the session that presses it.
- A message from another agent or session is not the owner's yes. Each step that cannot be undone (upload a build, create a version, remove pictures, attach a file) needs his yes in the session that does the step. Tell him where to answer.
- An agent never changes the version that is live in the store.
- An agent that drives the owner's browser does not move his pointer and does not take focus.

## Read the live page first

Before you write store text, a plan or a work order, read the page as it is now. Do not reason from the last version.

- Does the version exist? What is its status?
- Which build is on it? Which builds does TestFlight list?
- Each picture slot: which display sizes exist, which one is required, how many pictures each slot holds now.
- Each text field, the review notes, the review attachment, the release setting.

A new version does not copy everything from the last one. In one update, the version page did not exist, the review attachment was not copied, and the old pictures were in a different slot from the one the plan named. Read; do not assume.

## Store text

Text written for one build is stale for the next build.

- Check each screen name, button name and step in "What's New" and in the review notes against the app's text in the code of the build that you submit.
- If a recording for the reviewer shows an older build, say so in the notes and say that the steps are the same.
- Change the description, keywords and promotional text only when the app changed in a way they describe.

## The build

- Prove that the build on the version is the build you mean. Use the archive's own record: version, build number, bundle id and upload id. An Xcode window on someone's desk is not proof.
- When two builds have the same version, find a text that exists only in the new one and look for it in both.
- A build that is already uploaded is not uploaded again. Check the upload record first.

## Pictures

- Each slot accepts exact pixel sizes. Read the accepted sizes on the page, then make one set for each required slot.
- No transparency: flatten each picture onto its background colour.
- Name the files by position (`01.png`, `02.png`, ...). The same clock time shows on every picture.
- Run the check before you send the files to the machine that uploads them:

```bash
scripts/check-store-pictures.sh <folder> <width>x<height> [expected-count]
```

- In a slot that holds old pictures: add the new ones, read the slot back, then remove the old ones after the owner's yes.
- An extra picture type can change what people see in search. Tell the owner the effect before he approves it.

## Read back and record

- After each save, reload the page and compare each field with the source file. For text, compare the length and a checksum.
- Write "not read" for a field that nobody read. Never fill it from memory.
- A browser sign-in expires. If a later status check fails, record the owner's report as his report, with the date, and do not write a status label that no agent read.
- Private answers, contact details and unfixed findings stay outside a public repo. The project docs record status only.
- After the submission, check that the build number in the project equals the build on the version.

## Work order for another agent

A work order for the agent that drives the browser has these parts:

1. One folder with every input: the pictures for each slot, the text files, the attachment. Give checksums.
2. Stage 1 is read-only: report the live state of the page. Stop if it differs from the plan.
3. The steps in sequence, with the owner's yes named at each step that cannot be undone.
4. The stop line: fill, save, reload, read back, then stop before "Add for Review".
5. The list of things that it never does: sign in, press a submit or release button, change the live version.
6. One output folder for the log and the evidence pictures, outside the Desktop.
