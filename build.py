#!/usr/bin/env python3
"""Builds the Classic-pointer and Classic-pointer-dark Xcursor themes from src/*.svg.

Usage: python3 build.py   (needs python3-gobject, python3-cairo and librsvg2)

The SVGs are drawn for the light theme: white fill (#ffffff), black outline (#000000).
The dark theme swaps those two colors; the blue accent and the shadow stay as they are.
"""
import re
import shutil
import struct
from pathlib import Path

import cairo
import gi

gi.require_version("Rsvg", "2.0")
from gi.repository import Rsvg  # noqa: E402


def rect(x, y, size):
    r = Rsvg.Rectangle()
    r.x, r.y, r.width, r.height = x, y, size, size
    return r

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "themes"
SIZES = (24, 32, 48, 64, 96)  # the SVGs are drawn on a 32 px grid
FRAMES, FRAME_MS = 24, 42  # animated cursors: one turn per second
THEMES = {
    "Classic-pointer": ("Classic Pointer", "Classic white pointer with a black outline", False),
    "Classic-pointer-dark": ("Classic Pointer Dark", "Classic black pointer with a white outline", True),
}

# source svg -> (hotspot x, hotspot y on the 32 px grid, names it is installed under)
CURSORS = {
    "default": (3.5, 2.5, ["default", "arrow", "left_ptr", "top_left_arrow", "left-arrow", "zoom-in", "zoom-out"]),
    "pointer": (13.5, 2.5, ["pointer", "hand", "hand1", "hand2", "pointing_hand", "grab", "openhand",
                            "e29285e634086352946a0e7090d73106", "9d800788f1b08800ae810202380a0822",
                            "9141b49c8149039304290b508d208c40"]),
    "text": (15.5, 16, ["text", "xterm", "ibeam"]),
    "vertical-text": (16, 15.5, ["vertical-text", "048008013003cff3c00c801001200000"]),
    "crosshair": (15.5, 15.5, ["crosshair", "cross", "tcross", "cell", "plus", "color-picker"]),
    "help": (3.5, 2.5, ["help", "question_arrow", "whats_this", "left_ptr_help",
                        "5c6cd98b3f3ebcb1f9c7f1c204630408", "d9ce0ab605698f320427677b458ad60b"]),
    "progress": (3.5, 2.5, ["progress", "left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f",
                            "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"]),
    "wait": (15.5, 15.5, ["wait", "watch"]),
    "not-allowed": (15.5, 15.5, ["not-allowed", "no-drop", "crossed_circle", "forbidden", "circle",
                                 "dnd-no-drop", "dnd-none", "03b6e0fcb3499374a867c041f52298f0"]),
    "move": (15.5, 15.5, ["move", "all-scroll", "fleur", "size_all", "grabbing", "closedhand", "dnd-move",
                          "4498f0e0c1937ffe01fd06f973665830", "9081237383d90e509aa00f00170e968f",
                          "fcf21c00b30f7e3f83fe0dfd12e71cff"]),
    "ns-resize": (15.5, 15.5, ["ns-resize", "n-resize", "s-resize", "size_ver", "sb_v_double_arrow",
                               "v_double_arrow", "row-resize", "top_side", "bottom_side", "double_arrow",
                               "00008160000006810000408080010102", "2870a09082c103050810ffdffffe0204"]),
    "ew-resize": (15.5, 15.5, ["ew-resize", "e-resize", "w-resize", "size_hor", "sb_h_double_arrow",
                               "h_double_arrow", "col-resize", "left_side", "right_side",
                               "028006030e0e7ebffc7f7070c0600140", "14fef782d02440884392942c11205230"]),
    "nwse-resize": (15.5, 15.5, ["nwse-resize", "nw-resize", "se-resize", "size_fdiag", "bd_double_arrow",
                                 "top_left_corner", "bottom_right_corner", "c7088f0f3e6c8088236ef8e1e3e70000"]),
    "nesw-resize": (15.5, 15.5, ["nesw-resize", "ne-resize", "sw-resize", "size_bdiag", "fd_double_arrow",
                                 "top_right_corner", "bottom_left_corner", "fcf1c3c7cd4491d801f1e1c78f100000"]),
    "up-arrow": (15.5, 3.5, ["up-arrow", "center_ptr", "sb_up_arrow"]),
    "pencil": (3.5, 28.5, ["pencil", "draft"]),
    "copy": (3.5, 2.5, ["copy", "dnd-copy", "1081e37283d90000800003c07f3ef6bf",
                        "6407b0e94181790501fd1e167b474872", "08ffe1cb5fe6fc01f906f1c063814ccf"]),
    "alias": (3.5, 2.5, ["alias", "dnd-link", "link", "0876e1c15ff2fc01f906f1c363074c0f",
                         "3085a0e285430894940527032f8b26df", "640fb0e74195791501fd1ed57b41487f",
                         "a2a266d0498c3104214a47bd64ab0fc8"]),
    "context-menu": (3.5, 2.5, ["context-menu"]),
}

SPIN = re.compile(r'(id="spin" transform="rotate\()0( [\d.]+ [\d.]+\)")')


def dark(svg):
    return svg.replace("#ffffff", "#tmp").replace("#000000", "#ffffff").replace("#tmp", "#000000")


def frames(svg):
    """One svg per animation frame; cursors without a spinning part have a single frame."""
    if not SPIN.search(svg):
        return [svg]
    return [SPIN.sub(rf"\g<1>{360 * i / FRAMES:g}\g<2>", svg) for i in range(FRAMES)]


def render(svg, size):
    """svg -> premultiplied ARGB pixels, the format Xcursor stores."""
    handle = Rsvg.Handle.new_from_data(svg.encode())
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    handle.render_document(cairo.Context(surface), rect(0, 0, size))
    surface.flush()
    data, stride = surface.get_data(), surface.get_stride()
    rows = (bytes(data[y * stride:y * stride + size * 4]) for y in range(size))
    # cairo stores native-endian uint32 ARGB; Xcursor wants little-endian
    pixels = b"".join(rows)
    if struct.pack("=I", 1) != struct.pack("<I", 1):
        pixels = b"".join(struct.pack("<I", v) for v in struct.unpack(f">{size * size}I", pixels))
    return pixels


def xcursor(images):
    """images: [(nominal size, width, xhot, yhot, delay ms, pixels)] -> Xcursor file bytes."""
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images))
    pos = 16 + 12 * len(images)
    toc, chunks = b"", b""
    for size, width, xhot, yhot, delay, pixels in images:
        toc += struct.pack("<III", 0xFFFD0002, size, pos)
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, size, 1, width, width, xhot, yhot, delay) + pixels
        chunks += chunk
        pos += len(chunk)
    return header + toc + chunks


def build_theme(name, title, comment, is_dark):
    target = OUT / name
    shutil.rmtree(target, ignore_errors=True)
    (target / "cursors").mkdir(parents=True)
    (target / "index.theme").write_text(f"[Icon Theme]\nName={title}\nComment={comment}\nInherits=Adwaita\n")
    for source, (hx, hy, names) in CURSORS.items():
        svg = (SRC / f"{source}.svg").read_text()
        svg = dark(svg) if is_dark else svg
        svgs = frames(svg)
        delay = FRAME_MS if len(svgs) > 1 else 0
        images = []
        for size in SIZES:
            scale = size / 32
            for frame in svgs:
                images.append((size, size, int(hx * scale), int(hy * scale), delay, render(frame, size)))
        (target / "cursors" / names[0]).write_bytes(xcursor(images))
        for alias in names[1:]:
            (target / "cursors" / alias).symlink_to(names[0])


def preview():
    """preview.png: every cursor at 48 px, light theme on top, dark theme below."""
    cell, pad = 64, 8
    width = pad * 2 + cell * len(CURSORS)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, pad * 2 + cell * 2)
    ctx = cairo.Context(surface)
    ctx.set_source_rgb(0.55, 0.58, 0.62)
    ctx.paint()
    for row, is_dark in enumerate((False, True)):
        for col, source in enumerate(CURSORS):
            svg = (SRC / f"{source}.svg").read_text()
            svg = frames(dark(svg) if is_dark else svg)[-1]
            handle = Rsvg.Handle.new_from_data(svg.encode())
            x, y = pad + col * cell + 8, pad + row * cell + 8
            handle.render_document(ctx, rect(x, y, 48))
    surface.write_to_png(str(ROOT / "preview.png"))


def main():
    names = [n for _, _, ns in CURSORS.values() for n in ns]
    duplicates = {n for n in names if names.count(n) > 1}
    if duplicates:
        raise SystemExit(f"cursor names listed twice: {sorted(duplicates)}")
    for name, (title, comment, is_dark) in THEMES.items():
        build_theme(name, title, comment, is_dark)
        print(f"built themes/{name} ({len(names)} cursor names)")
    preview()
    print("wrote preview.png")


if __name__ == "__main__":
    main()
