#!/usr/bin/env bash
# Encode a master (ideally ProRes .mov) into web-ready VP9 WebM + HEVC MP4 (+ optional AV1).
#
# Usage: encode.sh <input> <output-folder> <output-name> <width> <crf> [--sharpen] [--av1] [--scrub] [--frames N]
#   width : even number of pixels (height follows aspect ratio, kept even)
#   crf   : 0-51 on the H.265 scale; mapped to 0-63 for VP9/AV1 (crf * 63 / 51)
set -euo pipefail

usage() {
  echo "Usage: encode.sh <input> <output-folder> <output-name> <width> <crf> [--sharpen] [--av1] [--scrub] [--frames N]" >&2
  echo "Example: encode.sh hero.mov public/video hero 1920 32" >&2
  exit 1
}

[ $# -ge 5 ] || usage
input=$1; folder=${2%/}; name=$3; width=$4; crf=$5
shift 5

sharpen=0; av1=0; scrub=0; frames=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sharpen) sharpen=1 ;;
    --av1)     av1=1 ;;
    --scrub)   scrub=1 ;;
    --frames)  [ $# -ge 2 ] || usage; frames=$2; shift ;;
    *) echo "Unknown option: $1" >&2; usage ;;
  esac
  shift
done

is_int() { case "$1" in ''|*[!0-9]*) return 1 ;; *) return 0 ;; esac; }

[ -f "$input" ]  || { echo "Input file does not exist: $input" >&2; exit 1; }
[ -d "$folder" ] || { echo "Output folder does not exist: $folder" >&2; exit 1; }
is_int "$width" && [ "$width" -gt 0 ] || { echo "Width must be a positive integer" >&2; exit 1; }
[ $((width % 2)) -eq 0 ] || { echo "Width must be an even number" >&2; exit 1; }
is_int "$crf" && [ "$crf" -le 51 ] || { echo "CRF must be a number between 0 and 51" >&2; exit 1; }
[ -z "$frames" ] || is_int "$frames" || { echo "--frames needs a positive integer" >&2; exit 1; }
command -v ffmpeg >/dev/null 2>&1 || {
  echo "ffmpeg not found. Install: macOS 'brew install ffmpeg' | Windows 'winget install Gyan.FFmpeg' | Linux 'sudo apt install ffmpeg'" >&2
  exit 1
}

crf63=$((crf * 63 / 51))
vf="scale=${width}:-2"
[ $sharpen -eq 1 ] && vf="${vf},unsharp=5:5:1.0"

common=(-hide_banner -y -i "$input" -vf "$vf" -pix_fmt yuv420p -an)
[ -n "$frames" ] && common+=(-frames:v "$frames")
gop=()
[ $scrub -eq 1 ] && gop=(-g 1)

printf "CRF  H.265: %d   VP9/AV1: %d\n" "$crf" "$crf63"

echo "== VP9 / WebM"
ffmpeg "${common[@]}" -c:v libvpx-vp9 -crf "$crf63" -b:v 0 \
  -deadline good -cpu-used 1 -row-mt 1 ${gop[@]+"${gop[@]}"} "$folder/$name.webm"

echo "== H.265 / MP4"
ffmpeg "${common[@]}" -c:v libx265 -crf "$crf" -preset veryslow \
  -tag:v hvc1 -movflags +faststart ${gop[@]+"${gop[@]}"} "$folder/$name.mp4"

if [ $av1 -eq 1 ]; then
  echo "== AV1 / WebM"
  ffmpeg "${common[@]}" -c:v libsvtav1 -crf "$crf63" -preset 4 ${gop[@]+"${gop[@]}"} "$folder/$name.av1.webm"
fi

echo "== Sizes"
for f in "$input" "$folder/$name".*; do printf "%12d  %s\n" "$(wc -c < "$f")" "$f"; done
