---
name: web-video-export
description: Encode video for a website or app with ffmpeg, as VP9 WebM plus HEVC MP4, and write the video markup. Use when a video is exported, compressed or converted for the web, or when a video file is too big or makes a page slow.
---

# Web video export

Goal: a video that looks like the master and is as small as it can be.

## Steps

1. **Get a master.** Ask for a QuickTime `.mov` in Apple ProRes 4444 or 422 HQ. A file that is already H.264 gets compressed twice and comes out worse and bigger. If that is all the user has, use it and say a ProRes master gives a better result.
2. **Test the settings.** Run the script with `--frames 60` and compare the output with the master. Raise the CRF until you can see the loss, then go back one step.
3. **Encode the full video.** Run the script without `--frames`.
4. **Embed it** with the markup below.
5. **Report**: each file's size against the master, the width and CRF you used, and the `<video>` block. Say plainly if you did not play the result in Safari and in one Chromium browser.

Size guide: a short muted background loop stays under 2 MB, and a 10–20 s hero under 5 MB.

## The script

```bash
bash scripts/encode.sh <input> <output-folder> <output-name> <width> <crf> [--sharpen] [--av1] [--scrub] [--frames N]
bash scripts/encode.sh hero.mov public/video hero 1920 32
```

It writes `<name>.webm` (VP9) and `<name>.mp4` (HEVC), with no audio, and prints the sizes.

- `width`: an even number. 1920 for most heroes, 3840 for full-bleed 4K, 1280 or less for small or background clips. The height follows the aspect ratio.
- `crf`: on the H.265 scale, 0–51. Lower is sharper and bigger. Start at 28–32. Use 34–40 for soft or background footage and 20–24 for sharp UI or text.
- `--sharpen`: use it when you scale down, so the video stays crisp on a retina screen.
- `--av1`: also writes `<name>.av1.webm`, the smallest file.
- `--scrub`: makes every frame a keyframe, for scroll-driven animation. Seeking is smooth and the files are much bigger.
- `--frames N`: encodes only the first N frames, for a quick test.

To write an ffmpeg command by hand, for example to keep the audio, read the script first: its comments say why each flag is there.

## Embed

```html
<video autoplay muted loop playsinline preload="metadata" poster="hero-poster.jpg">
  <source src="hero.av1.webm" type='video/webm; codecs="av01.0.05M.08"'>
  <source src="hero.mp4"  type='video/mp4; codecs="hvc1"'>
  <source src="hero.webm" type='video/webm; codecs="vp9"'>
</video>
```

- A browser takes the first source it can play. Keep AV1 first, if you made it, then HEVC, then VP9.
- `autoplay` needs `muted`, and iOS also needs `playsinline`.
- `poster` is a compressed image of the first frame, so nothing flashes blank.
- Use `preload="none"` for a video below the fold.

## When the result is wrong

- **Still too big**: reduce the width first, then raise the CRF, then shorten the loop.
- **Banding in gradients**: lower the CRF by 2–4, or add slight grain to the master.
- **ffmpeg is missing**: the script prints the install command. Give it to the user; let them install it.
