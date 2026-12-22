#!/usr/bin/env python3
"""Site palette test: every colour in a website's source must be one of the site's own palette colours.

The palette is the set of colours that one CSS file defines as custom properties, for example
`--ink: #070707;`. The script then reads every hex colour (#RGB, #RRGGBB, #RRGGBBAA) and every
rgb()/rgba() colour in the site's own source files and prints three reports:

  1. Off-palette colours: colours that are not in the palette. Any of these fails the test.
     Read each flagged line before you report it: text such as an issue number "#123" or a
     link target "#facade" has the shape of a hex colour and is not one.
  2. Repeated palette colours: palette colours written as raw values outside the palette file.
     Not a failure. It shows how many places must change when the palette changes.
  3. Unused tokens: custom properties that the palette file defines and that no file reads with var().
     Not a failure.

Usage:  python3 check-site-palette.py <site folder> [--palette <css file>]
        Without --palette, the script uses the CSS file that defines the most colour tokens.
Exit code 0 = pass, 1 = an off-palette colour was found, 2 = no palette could be found.

Not covered: hsl(), oklch() and named colours such as "white"; palettes that are not written as
hex custom properties; colours that code builds while the page runs.
"""

import argparse
import pathlib
import re
import sys

RgbColour = tuple[int, int, int]

CHECKED_SUFFIXES = {
    ".css", ".scss", ".sass", ".less",
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".html", ".svg", ".json", ".vue", ".svelte", ".astro",
}
STYLESHEET_SUFFIXES = {".css", ".scss", ".sass", ".less"}
SKIPPED_FOLDERS = {"node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", ".vercel", ".git", "coverage"}
# Lock files hold package hashes, not colours.
SKIPPED_FILE_NAMES = {"package-lock.json", "npm-shrinkwrap.json"}

HEX_COLOUR_PATTERN = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB_COLOUR_PATTERN = re.compile(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})")
# A colour token: a custom property whose value is one hex colour, such as "--ink: #070707;".
COLOUR_TOKEN_PATTERN = re.compile(r"(--[a-zA-Z0-9-]+)\s*:\s*#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\s*;")
# Any custom property definition, colour or not.
TOKEN_DEFINITION_PATTERN = re.compile(r"(?<![a-zA-Z0-9-])(--[a-zA-Z0-9-]+)\s*:")

MAXIMUM_LOCATIONS_SHOWN_PER_COLOUR = 5


def hex_to_rgb(hex_digits: str) -> RgbColour:
    if len(hex_digits) == 3:
        hex_digits = "".join(digit * 2 for digit in hex_digits)
    # An 8-digit colour carries alpha in its last two digits; only the colour matters here.
    return (int(hex_digits[0:2], 16), int(hex_digits[2:4], 16), int(hex_digits[4:6], 16))


def rgb_to_hex_text(colour: RgbColour) -> str:
    return "#{:02X}{:02X}{:02X}".format(*colour)


def colours_in_line(line: str) -> list[RgbColour]:
    found_colours = [hex_to_rgb(match.group(1)) for match in HEX_COLOUR_PATTERN.finditer(line)]
    for match in RGB_COLOUR_PATTERN.finditer(line):
        red, green, blue = (int(value) for value in match.groups())
        if red <= 255 and green <= 255 and blue <= 255:
            found_colours.append((red, green, blue))
    return found_colours


def colour_distance(first_colour: RgbColour, second_colour: RgbColour) -> float:
    """Straight-line distance in RGB steps. 0 = the same colour, about 442 = black against white."""
    return sum((first_channel - second_channel) ** 2 for first_channel, second_channel in zip(first_colour, second_colour)) ** 0.5


def nearest_palette_colour(colour: RgbColour, palette_names_by_colour: dict[RgbColour, list[str]]) -> tuple[RgbColour, float]:
    nearest_colour = min(palette_names_by_colour, key=lambda palette_colour: colour_distance(colour, palette_colour))
    return nearest_colour, colour_distance(colour, nearest_colour)


def read_text_or_none(path: pathlib.Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def site_source_files(site_folder: pathlib.Path) -> list[pathlib.Path]:
    this_script = pathlib.Path(__file__).resolve()
    return [
        path
        for path in sorted(site_folder.rglob("*"))
        if path.is_file()
        and path.suffix in CHECKED_SUFFIXES
        and path.name not in SKIPPED_FILE_NAMES
        and path.resolve() != this_script
        and not SKIPPED_FOLDERS.intersection(path.relative_to(site_folder).parts)
    ]


def colour_tokens_in_text(file_text: str) -> list[tuple[str, RgbColour]]:
    """Every (token name, colour) pair. A list, because one token can have one colour per mode, such as a dark and a light --background."""
    return [(match.group(1), hex_to_rgb(match.group(2))) for match in COLOUR_TOKEN_PATTERN.finditer(file_text)]


def find_palette_file(source_files: list[pathlib.Path]) -> pathlib.Path | None:
    """The stylesheet that defines the most colour tokens."""
    best_file: pathlib.Path | None = None
    best_token_count = 0
    for path in source_files:
        if path.suffix not in STYLESHEET_SUFFIXES:
            continue
        file_text = read_text_or_none(path)
        if file_text is None:
            continue
        token_count = len(colour_tokens_in_text(file_text))
        if token_count > best_token_count:
            best_file, best_token_count = path, token_count
    return best_file


def unused_token_names(palette_file_text: str, all_source_text: str) -> list[str]:
    """Tokens that the palette file defines and that no file reads with var(--name)."""
    defined_token_names = sorted(set(TOKEN_DEFINITION_PATTERN.findall(palette_file_text)))
    unused_names = []
    for token_name in defined_token_names:
        # The character after the name must end it, so "--card" does not count the uses of "--card-gap".
        # A script can also read a token by its quoted name, as in getPropertyValue("--ink").
        exact_use_pattern = re.compile(r"var\(\s*" + re.escape(token_name) + r"\s*[,)]|[\"']" + re.escape(token_name) + r"[\"']")
        if not exact_use_pattern.search(all_source_text):
            unused_names.append(token_name)
    return unused_names


def run_self_test() -> None:
    """The checker must read each colour form, flag a colour one step off the palette, and match token names exactly."""
    ink: RgbColour = (0x07, 0x07, 0x07)
    assert colours_in_line("color: #070707; fill: #FFF; stroke: #07070780;") == [ink, (255, 255, 255), ink], "self-test failed: hex forms"
    assert colours_in_line("rgb(7 7 7 / 0.5) rgba(7, 7, 8, 1)") == [ink, (7, 7, 8)], "self-test failed: rgb forms"
    assert colours_in_line('href="#" url(%23grain) #grain') == [], "self-test failed: a non-colour was read as a colour"
    palette_names_by_colour = {ink: ["--ink"]}
    one_step_off_ink: RgbColour = (0x07, 0x07, 0x08)
    assert one_step_off_ink not in palette_names_by_colour, "self-test failed: a near-miss colour slips through"
    assert nearest_palette_colour(one_step_off_ink, palette_names_by_colour) == (ink, 1.0), "self-test failed: nearest colour"
    assert colour_tokens_in_text("--ink: #070707; --gap: 8px;") == [("--ink", ink)], "self-test failed: colour tokens"
    two_mode_tokens = colour_tokens_in_text("[data-mode=dark] { --background: #070707; } [data-mode=light] { --background: #ffffff; }")
    assert two_mode_tokens == [("--background", ink), ("--background", (255, 255, 255))], "self-test failed: a token with one colour per mode lost a colour"
    token_text = "--card: #111111; --card-gap: 30px; --never-read: 1px;"
    assert unused_token_names(token_text, "padding: var(--card-gap);") == ["--card", "--never-read"], "self-test failed: unused tokens"


def main() -> int:
    run_self_test()

    argument_parser = argparse.ArgumentParser(description="Fail on any colour in a website's source that is not in the site's palette.")
    argument_parser.add_argument("site_folder", type=pathlib.Path)
    argument_parser.add_argument("--palette", type=pathlib.Path, default=None, help="CSS file that defines the palette as custom properties")
    arguments = argument_parser.parse_args()

    site_folder = arguments.site_folder.resolve()
    source_files = site_source_files(site_folder)
    palette_file = arguments.palette.resolve() if arguments.palette else find_palette_file(source_files)
    palette_file_text = read_text_or_none(palette_file) if palette_file else None
    if palette_file is None or palette_file_text is None:
        print("No palette found: no stylesheet defines a colour token such as '--ink: #070707;'. Pass --palette <css file>.")
        return 2

    palette_names_by_colour: dict[RgbColour, list[str]] = {}
    for token_name, token_colour in colour_tokens_in_text(palette_file_text):
        if token_name not in palette_names_by_colour.setdefault(token_colour, []):
            palette_names_by_colour[token_colour].append(token_name)
    if not palette_names_by_colour:
        print(f"No palette found: {palette_file} defines no colour token such as '--ink: #070707;'.")
        return 2

    def display_path(path: pathlib.Path) -> str:
        return str(path.relative_to(site_folder)) if path.is_relative_to(site_folder) else str(path)

    print(f"Palette: {len(palette_names_by_colour)} colours from {display_path(palette_file)}")
    for palette_colour, token_names in palette_names_by_colour.items():
        print(f"  {rgb_to_hex_text(palette_colour)}  {', '.join(token_names)}")

    off_palette_locations: dict[RgbColour, list[str]] = {}
    repeated_palette_counts_by_file: dict[str, int] = {}
    all_source_text_parts: list[str] = []
    for path in source_files:
        file_text = read_text_or_none(path)
        if file_text is None:
            continue
        all_source_text_parts.append(file_text)
        is_palette_file = path.resolve() == palette_file
        for line_number, line in enumerate(file_text.splitlines(), start=1):
            for colour in colours_in_line(line):
                if colour not in palette_names_by_colour:
                    off_palette_locations.setdefault(colour, []).append(f"{display_path(path)}:{line_number}")
                elif not is_palette_file:
                    repeated_palette_counts_by_file[display_path(path)] = repeated_palette_counts_by_file.get(display_path(path), 0) + 1

    print()
    total_off_palette_uses = sum(len(locations) for locations in off_palette_locations.values())
    print(f"1. Off-palette colours: {len(off_palette_locations)} different, {total_off_palette_uses} uses")
    for colour, locations in sorted(off_palette_locations.items(), key=lambda item: -len(item[1])):
        nearest_colour, distance = nearest_palette_colour(colour, palette_names_by_colour)
        nearest_names = ", ".join(palette_names_by_colour[nearest_colour])
        use_word = "use" if len(locations) == 1 else "uses"
        print(f"  {rgb_to_hex_text(colour)}  {len(locations)} {use_word}  nearest: {nearest_names} {rgb_to_hex_text(nearest_colour)}, {distance:.0f} RGB steps away")
        for location in locations[:MAXIMUM_LOCATIONS_SHOWN_PER_COLOUR]:
            print(f"      {location}")
        if len(locations) > MAXIMUM_LOCATIONS_SHOWN_PER_COLOUR:
            print(f"      and {len(locations) - MAXIMUM_LOCATIONS_SHOWN_PER_COLOUR} more")

    print()
    print(f"2. Palette colours written as raw values outside {display_path(palette_file)} (not a failure):")
    for file_name, use_count in sorted(repeated_palette_counts_by_file.items()):
        print(f"  {file_name}: {use_count}")
    if not repeated_palette_counts_by_file:
        print("  none")

    print()
    print("3. Tokens that no file reads with var() (not a failure):")
    unused_names = unused_token_names(palette_file_text, "\n".join(all_source_text_parts))
    print("  " + (", ".join(unused_names) if unused_names else "none"))

    print()
    if off_palette_locations:
        print("FAIL: the site uses colours that are not in its palette.")
        return 1
    print("Every colour is a palette colour. PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
