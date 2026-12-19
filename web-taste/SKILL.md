---
name: web-taste
description: Yaas's taste and working rules for detailing a website or web app. Use this whenever Yaas is making, restyling, animating or reviewing any website, web app, landing page, hero section, dashboard or other page that renders in a browser, even if he only asks for "a page", a small tweak, a tagline, or a scroll animation, and even if he never mentions design. Read it before writing the first line of markup, picking a colour, adding motion, or putting text on screen.
---

# Web taste

These are Yaas's own answers about how he likes a web page detailed, gathered while building a scroll-driven hero with him. He is the developer and the taste holder. The rules below let you get most of the way without asking; the places marked **ask** are where he has said his call is required, so ask rather than guess.

He should not have to point out basic craft one item at a time. Before showing him anything, run the checklist at the end.

## 1. Identity and uniformity

Take colour, type and shape from the product's own identity (its app, its icon, its existing theme files), not from a generic palette. Apply that identity uniformly: one system across the whole page, the same accent meaning the same thing everywhere.

**Yaas Gold is `#D8A13C`.** Every gold, ochre or amber in any of his websites is exactly this colour, never a near match. Every website gets the Yaas Gold test: copy `scripts/check-yaas-gold.py` from this skill into the site's `scripts/` folder, wire it as the site's test (`"test": "python3 scripts/check-yaas-gold.py"`), and run it before the build (`"build": "npm test && ..."`) so a wrong gold stops the build. It fails on any gold-looking colour in the source that is not `#D8A13C`. Run it before showing him work.

He does not reach for blue. Do not choose a blue-led palette on your own; use blue only where the product's identity already contains it.

Why: a page that borrows a stock dark-blue-and-green look reads as machine-made. Uniformity is what makes it feel like one product.

## 2. Light is earned and staged

Strong glow is allowed, but only if it never overbears the other components on screen. Small details may have their own light; a climactic moment may have a big one. What matters is sequencing over time: as an animation moves toward its climax, the earlier, smaller details dim so the climax owns the frame.

Default to thin, flat marks that never add up to white. Texture (grids, dots, noise) sits behind the subject at low opacity; if it competes with colour or motion, turn it down.

## 3. Information is timed, not deleted

Do not show information before the viewer has the context to read it. A counter or label about something the visitor has not yet been introduced to is premature. Premature does not mean remove: move it to a later animation or section, or give the explanation first.

The exception is information placed deliberately to provoke curiosity. Telling the two apart is a judgement call. **Ask** him before adding, keeping or dropping any on-screen information whose purpose a first-time visitor could not state.

Decorative labels that mean nothing to a visitor (stage names, internal counters) should not be on screen at all.

## 4. Control the scroll, once

He likes to control the scroll so an animation is actually seen: hold the page until the sequence has played, and let the ending rest for a beat or two before releasing. But never frustrate the visitor. Once someone has been through the animation, coming back to that section must not force them through it again; remember it on the device.

Hold by making the page end at the section until it finishes. Do not let the page scroll past and then snap back.

Motion must respond on the very first scroll tick, then play at an authored pace. A fast flick should be slowed, not obeyed, so the motion is still watchable. Fades have no visible start or end; camera and layout moves ease in and out. Stepping, popping or an abrupt start is a defect.

## 5. Symmetry by default, judged by eye

Assume symmetry until he says otherwise, and apply it to everything: information, visuals, animation, titles and copy, not only layout. Left and right should carry the same weight; elements that belong together share one axis.

Symmetry here means optical balance, not mathematical centring. Apple's icons are rarely dead-centre in their containers because they are placed for the eye. When the optically right position differs from the measured centre, **ask** which he wants.

## 6. Feeling before realism

Realism comes second. If bending the literal truth of the data or the geography gets the feeling across better, bend it; that is what makes games fun. Say what you changed so he can decide, but do not default to the literal version.

## 7. The words are his

He enjoys writing and editing his own copy. Never settle a headline or tagline alone, and avoid anything that sounds like marketing. Offer several variations (around six to ten short options) so he can find his own taste, and expect him to edit your pick. Prefer concrete nouns and halves of matching rhythm.

## 8. Variations

Ask before producing a set of design variations. One extra variation alongside your best attempt is fine without asking. When he does want to compare, let him switch between options live on the real page, label every control in plain words, and save a rollback point before changing direction.

## Standing rules

- No visible scrollbar on any page, ever. Keep scrolling; hide the bar (`scrollbar-width: none` and the WebKit equivalent). He considers a visible scrollbar poor detailing.
- Nothing overlaps. Two elements sharing the same space is a defect. Credits and attributions go in the footer, not over the artwork.
- The tab shows the product's logo on a transparent background and a short title (the product name only).
- Plain words in anything he will read or operate. No unlabelled controls, no internal jargon.
- Never mark the current page, selection or focus with a glowing golden dot. Mark it with a faint, thin glowing line instead (for example under the current menu title). Menu titles sit freely and faintly, with no pill or box around them.

## Checklist before showing him work

Run through this yourself; he expects these without being told.

- Title, favicon, description and social tags are set; the page has a main landmark and a real heading.
- The page still shows something sensible if a script, CDN, font or data file fails, and with reduced motion.
- It works at phone portrait, phone landscape and a large desktop; nothing clips or overlaps; safe areas are respected.
- First paint does not wait on a slow third party.
- Resizing does not jank; nothing heavy runs every frame that only needs to run on change.
- No leftover debug text, placeholder labels or dead code on screen.
- The Yaas Gold test (`scripts/check-yaas-gold.py`) is in the site, wired into its test and build, and passes.
- You have looked at it in a browser, not just read the code.

Then tell him plainly what you verified and what you could not.
