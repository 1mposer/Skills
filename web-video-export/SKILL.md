---
name: web-video-export
description: Export, compress and embed video so it looks sharp and stays tiny — the ProRes-master → ffmpeg → VP9 WebM + HEVC MP4 (+ optional AV1) pipeline, with a ready encode script and the HTML video markup. Use this whenever any video is being exported, rendered, converted, compressed, re-encoded, resized, optimized or added to a website or app — hero videos, background loops, product clips, scroll-scrubbed animations, screen recordings, After Effects/Premiere/Final Cut/DaVinci/Figma/Rive/Unicorn Studio exports, ".mov is too big", "make this mp4 smaller", "the video makes my site slow", webm, mp4, HEVC, H.265, VP9, AV1 or ffmpeg — even when the user doesn't say "web" or "compress".
---

# Web video export

Goal: a video that looks like the master and weighs almost nothing, so putting video on a page never makes the page slow.

## Size budget

**Make the file as small as it can be while it still looks like the master.** Lower quality (raise CRF) until the eye can see the difference, then step back one notch.

> Owner's target from the original notes: "at least 5 KB, at max 10 KB". Real video can't reach that, so the owner probably meant MB or a per-second rate. **Ask the user what budget they mean when it matters, and edit this line once it's settled.** Until then, as a rule of thumb: a short muted background loop should be well under 2 MB, and a 10–20 s hero under ~5 MB.

## Pipeline

1. **Export a lossless-ish master first.** From the editing or design tool, export QuickTime `.mov` with **Apple ProRes 4444** (or ProRes 422 HQ) at maximum quality. Don't export an H.264/MP4 and then compress that. It compresses twice, throws detail away and produces *bigger* final files. If the user only has an already-compressed file, work from it, but tell them a ProRes master would give a better result.
2. **Encode the web files from the master with ffmpeg**, as two files that together cover ~94 % of browsers:
   - **WebM + VP9**: Chrome, Firefox, Edge, Android.
   - **MP4 + H.265/HEVC** tagged `hvc1`: Safari on iOS and macOS.
   - Optional **AV1** (`.webm` or `.mp4`): smallest file where supported. Add it as an extra first `<source>`, never as the only one.
3. **Embed with `<source>` fallbacks** (markup below).
4. **Check the result**: file sizes, a visual compare against the master, and playback in Safari plus one Chromium browser if possible.

## Use the bundled script

`scripts/encode.sh` validates inputs and writes both files in one go:

```bash
bash scripts/encode.sh <input> <output-folder> <output-name> <width> <crf> [--sharpen] [--av1] [--scrub] [--frames N]
# e.g.
bash scripts/encode.sh hero.mov public/video hero 1920 32
```

- `width`: even number. 3840 for full-bleed 4K heroes, 1920 for most heroes, 1280 or less for small or background clips. Height follows the aspect ratio and is kept even (`scale=W:-2`). An odd height breaks yuv420p and x265.
- `crf`: given on the **H.265 scale (0–51)**. The script maps it to VP9/AV1's 0–63 scale as `crf × 63 / 51`. Lower means better quality and a bigger file. Start at **28–32**. Go up (34–40) for soft or background footage and down (20–24) for sharp UI or text.
- `--sharpen`: adds `unsharp=5:5:1.0`. Use it when downscaling, because a low-res video on a retina screen looks blurry.
- `--av1`: also writes `<name>.av1.webm` (libsvtav1).
- `--scrub`: every frame becomes a keyframe (`-g 1`), for scroll-driven frame-by-frame animation. Seeking is smooth, but files get much bigger.
- `--frames N`: encodes only the first N frames. Use it for quick quality tests before a full, slow encode.

Audio is stripped (`-an`) because web background and hero video plays muted. If the video needs sound, drop `-an` and add `-c:a libopus -b:a 96k` (WebM) or `-c:a aac -b:a 128k` (MP4).

## Raw commands (what the script runs)

```bash
# VP9 / WebM  (crf 0–63; -b:v 0 = pure constant quality)
ffmpeg -i in.mov -c:v libvpx-vp9 -crf 40 -b:v 0 -vf "scale=1920:-2" \
  -deadline good -cpu-used 1 -row-mt 1 -pix_fmt yuv420p -an out.webm

# H.265 / MP4 for Safari  (crf 0–51)
ffmpeg -i in.mov -c:v libx265 -crf 32 -vf "scale=1920:-2" -preset veryslow \
  -tag:v hvc1 -pix_fmt yuv420p -movflags +faststart -an out.mp4
```

Why these flags:
- `-tag:v hvc1`: Apple devices expect the `hvc1` sample entry. Without it Safari may refuse to play the HEVC file.
- `-movflags +faststart`: moves the index to the front so playback starts before the download finishes.
- `-deadline good -cpu-used 0|1`: the original notes used `-deadline best`, but ffmpeg's own docs say `best` "should be avoided as it may give worse quality output than good". `good` with a low `-cpu-used` is the slow, high-quality setting.
- `-pix_fmt yuv420p`: ProRes 4444 is 4:4:4 and may carry alpha. Browsers want 4:2:0. This also fixes the "green screen" H.265 output.

## Embed

```html
<video autoplay muted loop playsinline preload="metadata" poster="hero-poster.jpg">
  <!-- optional, smallest where supported -->
  <source src="hero.av1.webm" type='video/webm; codecs="av01.0.05M.08"'>
  <source src="hero.mp4"  type='video/mp4; codecs="hvc1"'>
  <source src="hero.webm" type='video/webm; codecs="vp9"'>
</video>
```

- Put the HEVC `<source>` **before** VP9. Safari then picks HEVC, and Chromium browsers skip what they can't play and take VP9. If HEVC goes last, some Safari versions grab the VP9 file instead.
- `autoplay` only works with `muted` and `playsinline` (iOS).
- Add a `poster` (a compressed JPG/WebP of frame 1) so nothing flashes blank. Use `preload="none"` for below-the-fold video.
- To cover every browser (very old or Firefox-only setups without HEVC/VP9), add an H.264 MP4 last as an extra fallback (`-c:v libx264 -crf 23 -preset veryslow -pix_fmt yuv420p -movflags +faststart`).

## Installing ffmpeg

Check with `ffmpeg -version` before encoding. If it's missing, tell the user and give the line for their OS rather than installing it silently:
- macOS: `brew install ffmpeg`
- Windows: `winget install Gyan.FFmpeg` (then open a new terminal)
- Linux: `sudo apt install ffmpeg` (or the distro's package manager)

Check that the build has the encoders: `ffmpeg -hide_banner -encoders | grep -E "libvpx-vp9|libx265|libsvtav1"`.

## Troubleshooting

- **Green or garbled H.265 output**: add `-pix_fmt yuv420p` (the script already does).
- **Testing settings is slow**: use `--frames 60` (`-frames:v N`) to render just the start, compare, then do the full run.
- **Scroll-scrubbed video stutters when seeking**: re-encode with `--scrub` (`-g 1`).
- **"width not divisible by 2" or similar**: use an even width. The script enforces this.
- **Banding in gradients**: lower CRF by 2–4, or add slight grain in the master.
- **Still too big**: reduce width first (the biggest win), then raise CRF, then shorten or trim the loop. Report the before and after sizes.

## Reporting back

Say which files you produced, their sizes against the master, the width/CRF used, and paste the `<video>` block. Say plainly if you couldn't preview the result in a browser.
