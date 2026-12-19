"""Yaas Gold test: every gold colour in a website must be exactly #D8A13C.

Finds every hex colour (#RGB, #RRGGBB, #RRGGBBAA) and every rgb()/rgba() colour in the site's own
source files, marks the ones that look gold (hue 25 to 55 degrees, clearly saturated, not too dark
or too light), and fails if any of those is not Yaas Gold.

Usage:  python3 scripts/check-yaas-gold.py [site folder]   (default: the folder above this script)
Exit code 0 = pass, 1 = a wrong gold was found.
"""

import colorsys
import pathlib
import re
import sys

YAAS_GOLD = (0xD8, 0xA1, 0x3C)

CHECKED_SUFFIXES = {
    ".css", ".scss", ".sass", ".less",
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".html", ".svg", ".json", ".vue", ".svelte", ".astro",
}
SKIPPED_FOLDERS = {"node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", ".vercel", ".git", "coverage"}

HEX_COLOUR_PATTERN = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB_COLOUR_PATTERN = re.compile(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})")


def hex_to_rgb(hex_digits: str) -> tuple[int, int, int]:
    if len(hex_digits) == 3:
        hex_digits = "".join(digit * 2 for digit in hex_digits)
    # An 8-digit colour carries alpha in its last two digits; only the colour matters here.
    return tuple(int(hex_digits[index : index + 2], 16) for index in (0, 2, 4))


def looks_gold(red: int, green: int, blue: int) -> bool:
    hue, lightness, saturation = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    hue_degrees = hue * 360
    return 25 <= hue_degrees <= 55 and saturation >= 0.35 and 0.25 <= lightness <= 0.8


def site_files(site_folder: pathlib.Path) -> list[pathlib.Path]:
    this_script = pathlib.Path(__file__).resolve()
    return [
        path
        for path in sorted(site_folder.rglob("*"))
        if path.is_file()
        and path.suffix in CHECKED_SUFFIXES
        and path.resolve() != this_script
        and not SKIPPED_FOLDERS.intersection(path.relative_to(site_folder).parts)
    ]


def run_self_test() -> None:
    """The checker must accept Yaas Gold and flag a gold one step away from it."""
    near_miss_gold = (0xD8, 0xA2, 0x3C)
    assert looks_gold(*YAAS_GOLD), "self-test failed: Yaas Gold is not seen as gold"
    assert looks_gold(*near_miss_gold) and near_miss_gold != YAAS_GOLD, "self-test failed: a near-miss gold slips through"


def main() -> int:
    run_self_test()
    site_folder = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent

    yaas_gold_uses = 0
    wrong_golds: list[str] = []
    for path in site_files(site_folder):
        try:
            file_text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(file_text.splitlines(), start=1):
            found_colours = [hex_to_rgb(match.group(1)) for match in HEX_COLOUR_PATTERN.finditer(line)]
            found_colours += [tuple(int(value) for value in match.groups()) for match in RGB_COLOUR_PATTERN.finditer(line)]
            for colour in found_colours:
                if not looks_gold(*colour):
                    continue
                if colour == YAAS_GOLD:
                    yaas_gold_uses += 1
                else:
                    hex_text = "#{:02X}{:02X}{:02X}".format(*colour)
                    wrong_golds.append(f"{path.relative_to(site_folder)}:{line_number}  {hex_text}  {line.strip()[:90]}")

    print(f"Yaas Gold #D8A13C found {yaas_gold_uses} times in {site_folder.name}.")
    if wrong_golds:
        print(f"FAIL: {len(wrong_golds)} gold colours are not Yaas Gold:")
        for wrong_gold in wrong_golds:
            print("  " + wrong_gold)
        return 1
    print("Every gold is Yaas Gold. PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
