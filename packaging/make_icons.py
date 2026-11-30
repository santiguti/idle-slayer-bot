"""Draw every Idle Slayer Bot image from one source (run it again after changing any of them):

    .venv/bin/python packaging/make_icons.py          (Windows: .venv\\Scripts\\python.exe packaging\\make_icons.py)

The mark is a downward sword over a cog (the slayer, on automatic) on the window's plum tile in the copper frame of
the game's dialogs, 32x32 pixel art. The wordmark is "Idle Slayer Bot" in a hand-made 5x7 pixel font. Written:
- idle_runner/ui/assets/: icon.png (the window's icon), icon.ico (the Windows exe's, crisp at every size) and
  logo.png (the sidebar's);
- docs/images/: banner.png (the README's, English) and es/banner.png, social-preview.png (the page's share image
  and GitHub's social preview) and es/social-preview.png, favicon-32.png and icon-192.png (the page's icons).
"""
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from idle_runner.png import write_png  # noqa: E402
from idle_runner.ui.theme import PALETTE  # noqa: E402

ASSETS = ROOT / "idle_runner" / "ui" / "assets"
IMAGES = ROOT / "docs" / "images"
N = 32  # the mark's size in pixels

STEEL, STEEL_DARK = "#E6E1EC", "#7C7289"
HANDLE = "#7A4A2E"
GOLD_DARK = "#B8862A"
COG_DARK = "#6E4FB8"
OUTLINE = "#0E0A12"


def rgb(hex_colour: str) -> np.ndarray:
    return np.array([int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.uint8)


def outline(img: np.ndarray, mask: np.ndarray) -> None:
    """A 1 px dark outline around `mask`, like the game's outlined sprites."""
    grown = mask.copy()
    grown[1:, :] |= mask[:-1, :]
    grown[:-1, :] |= mask[1:, :]
    grown[:, 1:] |= mask[:, :-1]
    grown[:, :-1] |= mask[:, 1:]
    img[grown & ~mask] = rgb(OUTLINE)


def mark() -> np.ndarray:
    """The 32x32 mark: tile and frame, the cog, then the sword over it."""
    img = np.empty((N, N, 3), dtype=np.uint8)
    img[:] = rgb(PALETTE.raised)
    img[:2, :] = img[-2:, :] = img[:, :2] = img[:, -2:] = rgb(PALETTE.frame)
    for y, x in ((0, 0), (0, N - 2), (N - 2, 0), (N - 2, N - 2)):
        img[y:y + 2, x:x + 2] = rgb(PALETTE.stud)

    # The cog: a ring (radius 6-10) with eight teeth out to 12.6, its edges a shade darker.
    centre = (N - 1) / 2
    cog, edge = np.zeros((N, N), dtype=bool), np.zeros((N, N), dtype=bool)
    for y in range(N):
        for x in range(N):
            r = math.hypot(x - centre, y - centre)
            angle = math.degrees(math.atan2(y - centre, x - centre)) % 45
            tooth = angle < 12 or angle > 33
            if 6 <= r <= 10.2 or (tooth and 10.2 < r <= 12.6):
                cog[y, x] = True
                edge[y, x] = r > 9.2 or r < 7 or (tooth and r > 11.6)
    outline(img, cog)
    img[cog] = rgb(PALETTE.accent)
    img[edge] = rgb(COG_DARK)

    # The sword, point down, two columns wide (x 15-16): pommel, handle, guard, blade.
    top, bottom, x = 4, 28, 15
    parts = [(x, top, x + 1, top + 1, PALETTE.accent), (x, top + 2, x + 1, top + 5, HANDLE),
             (x - 5, top + 6, x + 6, top + 7, PALETTE.gold), (x, top + 8, x, bottom - 1, STEEL),
             (x + 1, top + 8, x + 1, bottom - 1, STEEL_DARK)]
    sword = np.zeros((N, N), dtype=bool)
    for x0, y0, x1, y1, _ in parts:
        sword[y0:y1 + 1, x0:x1 + 1] = True
    sword[bottom, x + 1] = True
    outline(img, sword)
    for x0, y0, x1, y1, colour in parts:
        img[y0:y1 + 1, x0:x1 + 1] = rgb(colour)
    img[top + 7, x - 5:x + 7] = rgb(GOLD_DARK)  # the guard's shadow
    img[bottom, x + 1] = rgb(STEEL_DARK)  # the tip
    return img


def scaled(img: np.ndarray, size: int) -> np.ndarray:
    """The mark at `size` px: whole pixels up, a box filter down (as the OS would, but from the exact pixels)."""
    if size >= N:
        k = size // N
        return img.repeat(k, axis=0).repeat(k, axis=1)
    k = N // size
    return img.reshape(size, k, size, k, 3).mean(axis=(1, 3)).round().astype(np.uint8)


# 5x7 capitals and lower case on 9 rows: rows 0-6 above the line, 7-8 for descenders (g, j, p, q, y).
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".####"],
    "f": ["..##", ".#..", "####", ".#..", ".#..", ".#..", ".#.."],
    "g": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "j": ["..#", "...", "..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"],
    "l": ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": [".", ".", ".", ".", ".", ".", "#", "#"],
    "·": [".", ".", ".", ".", "#", ".", "."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}
ROWS = 9


def text_mask(words: str) -> np.ndarray:
    """The text's pixels (ROWS high), one blank column between letters."""
    columns: list[list[str]] = []
    for char in words:
        glyph = GLYPHS[char] + ["." * len(GLYPHS[char][0])] * (ROWS - len(GLYPHS[char]))
        columns += [[row[x] for row in glyph] for x in range(len(glyph[0]))] + [["."] * ROWS]
    return np.array(columns[:-1]).T == "#"


def text(words: str, scale: int, background: str, colour: str, shadow: str = "#000000") -> np.ndarray:
    """`words` at `scale`, with a hard 1-pixel shadow down and right like the game's outlined text."""
    mask = text_mask(words)
    height, width = mask.shape
    out = np.empty((height + 1, width + 1, 3), dtype=np.uint8)
    out[:] = rgb(background)
    out[1:, 1:][mask] = rgb(shadow)
    out[:-1, :-1][mask] = rgb(colour)
    return out.repeat(scale, axis=0).repeat(scale, axis=1)


def canvas(width: int, height: int, colour: str) -> np.ndarray:
    img = np.empty((height, width, 3), dtype=np.uint8)
    img[:] = rgb(colour)
    return img


def paste(dest: np.ndarray, src: np.ndarray, x: int, y: int) -> None:
    dest[y:y + src.shape[0], x:x + src.shape[1]] = src


def logo() -> np.ndarray:
    """The sidebar's: the mark at 64 px, "Idle Slayer" over "Bot" (in the SP purple)."""
    bg = PALETTE.bg
    first, second = text("Idle Slayer", 3, bg, PALETTE.text), text("Bot", 3, bg, PALETTE.accent)
    img = canvas(64 + 14 + first.shape[1], 64, bg)
    paste(img, scaled(mark(), 64), 0, 0)
    paste(img, first, 78, 3)  # 30 px: the y of "Slayer" reaches below the line
    paste(img, second[:24], 78, 37)  # "Bot" has nothing below the line
    return img


def chip(label: str, scale: int) -> np.ndarray:
    """A label on a raised tile with a copper edge, like the window's panels."""
    words = text(label, scale, PALETTE.raised, PALETTE.gold)[:8 * scale]
    pad = 3 * scale
    img = canvas(words.shape[1] + 2 * pad, words.shape[0] + 2 * pad, PALETTE.raised)
    paste(img, words, pad, pad)
    img[:scale // 2 or 1, :] = img[-(scale // 2 or 1):, :] = rgb(PALETTE.frame)
    img[:, :scale // 2 or 1] = img[:, -(scale // 2 or 1):] = rgb(PALETTE.frame)
    return img


def banner(width: int, height: int, tagline: str, mark_size: int, title_scale: int, tag_scale: int) -> np.ndarray:
    """The mark on the left, the wordmark and a tagline beside it, and the two platforms."""
    img = canvas(width, height, PALETTE.bg)
    img[-height // 8:, :] = rgb(PALETTE.surface)  # the ground the bot runs on
    img[-height // 8:-height // 8 + 4, :] = rgb(PALETTE.raised)
    title = text("Idle Slayer Bot", title_scale, PALETTE.bg, PALETTE.text)
    tag = text(tagline, tag_scale, PALETTE.bg, PALETTE.muted)
    chips = [chip("Windows", tag_scale), chip("Linux", tag_scale)]
    block_height = title.shape[0] + tag_scale * 6 + tag.shape[0] + tag_scale * 8 + chips[0].shape[0]
    gap = mark_size // 6
    block_width = mark_size + gap + max(title.shape[1], tag.shape[1])
    x0, y0 = (width - block_width) // 2, (height - height // 8 - block_height) // 2
    paste(img, scaled(mark(), mark_size), x0, (height - height // 8 - mark_size) // 2)
    x = x0 + mark_size + gap
    paste(img, title, x, y0)
    y = y0 + title.shape[0] + tag_scale * 6
    paste(img, tag, x, y)
    y += tag.shape[0] + tag_scale * 8
    for c in chips:
        paste(img, c, x, y)
        x += c.shape[1] + tag_scale * 5
    return img


def write_ico(path: Path, images: list[np.ndarray]) -> None:
    """A .ico holding each image as a PNG (Windows Vista and later read those at every size)."""
    pngs = []
    for img in images:
        tmp = path.with_suffix(f".{img.shape[0]}.png")
        write_png(tmp, img)
        pngs.append((img.shape[0], tmp.read_bytes()))
        tmp.unlink()
    header = struct.pack("<HHH", 0, 1, len(pngs))
    offset = len(header) + 16 * len(pngs)
    entries, data = b"", b""
    for size, png in pngs:
        side = 0 if size >= 256 else size  # 0 means 256
        entries += struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    path.write_bytes(header + entries + data)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (IMAGES / "es").mkdir(parents=True, exist_ok=True)
    icon = mark()
    write_png(ASSETS / "icon.png", scaled(icon, 256))
    write_ico(ASSETS / "icon.ico", [scaled(icon, s) for s in (16, 32, 64, 128, 256)])
    write_png(ASSETS / "logo.png", logo())
    write_png(IMAGES / "favicon-32.png", scaled(icon, 32))
    write_png(IMAGES / "icon-192.png", scaled(icon, 192))
    english, spanish = "Plays Idle Slayer for you, by reading the screen.", "Juega Idle Slayer por ti, mirando la pantalla."
    write_png(IMAGES / "banner.png", banner(1280, 320, english, 192, 7, 3))
    write_png(IMAGES / "es" / "banner.png", banner(1280, 320, spanish, 192, 7, 3))
    write_png(IMAGES / "social-preview.png", banner(1280, 640, english, 256, 9, 3))
    write_png(IMAGES / "es" / "social-preview.png", banner(1280, 640, spanish, 256, 9, 3))


if __name__ == "__main__":
    main()
