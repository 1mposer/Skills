#!/usr/bin/env bash
# Check a folder of App Store pictures before upload.
# Every PNG must have the exact pixel size of the slot and no alpha channel,
# because App Store Connect refuses a picture with the wrong size or with transparency.
#
# Usage:   check-store-pictures.sh <folder> <width>x<height> [expected-count]
# Example: check-store-pictures.sh ./pictures 1320x2868 6
# Needs ImageMagick 7 (the "magick" command).
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "usage: $(basename "$0") <folder> <width>x<height> [expected-count]" >&2
  exit 2
fi

picture_folder="$1"
expected_size="$2"
expected_count="${3:-}"

if ! command -v magick >/dev/null 2>&1; then
  echo "ImageMagick 7 is not installed (no 'magick' command)." >&2
  exit 2
fi

shopt -s nullglob
picture_files=("$picture_folder"/*.png "$picture_folder"/*.PNG)
picture_count="${#picture_files[@]}"
failure_count=0

if [ "$picture_count" -eq 0 ]; then
  echo "FAIL: no PNG files in $picture_folder"
  exit 1
fi

for picture_file in "${picture_files[@]}"; do
  # %A prints the alpha setting of the file: "Undefined" or "Off" means that the file has no alpha channel.
  actual_size="$(magick identify -format '%wx%h' "$picture_file")"
  alpha_setting="$(magick identify -format '%A' "$picture_file")"
  picture_problems=""

  if [ "$actual_size" != "$expected_size" ]; then
    picture_problems="size is $actual_size, expected $expected_size"
  fi
  if [ "$alpha_setting" != "Undefined" ] && [ "$alpha_setting" != "Off" ] && [ "$alpha_setting" != "False" ]; then
    picture_problems="${picture_problems:+$picture_problems; }has an alpha channel (flatten it onto the background colour)"
  fi

  if [ -n "$picture_problems" ]; then
    echo "FAIL: $(basename "$picture_file"): $picture_problems"
    failure_count=$((failure_count + 1))
  else
    echo "ok:   $(basename "$picture_file") $actual_size, no alpha"
  fi
done

if [ -n "$expected_count" ] && [ "$picture_count" -ne "$expected_count" ]; then
  echo "FAIL: found $picture_count pictures, expected $expected_count"
  failure_count=$((failure_count + 1))
fi

if [ "$failure_count" -gt 0 ]; then
  echo "$failure_count problem(s) found."
  exit 1
fi
echo "All $picture_count pictures pass."
