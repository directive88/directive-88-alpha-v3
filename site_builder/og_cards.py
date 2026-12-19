"""Pure-stdlib 1200x630 PNG Open Graph card generator for Directive 88-Alpha.

Generates compact (~5-8 KB) indexed-palette PNG share cards for recent field
intercepts and Directorate Briefings with zero third-party dependencies so
`python3 agent.py --render-only` remains 100% offline stdlib-only.
"""

from __future__ import annotations

import struct
import unicodedata
import zlib
from pathlib import Path
from typing import Any

WIDTH = 1200
HEIGHT = 630

# Indexed palette (color type 3): crisp obsidian-emerald & Directorate gold tones
PALETTE: list[tuple[int, int, int]] = [
    (7, 11, 10),      # 0: --bg (#070b0a)
    (12, 20, 18),     # 1: --surface (#0c1412)
    (16, 28, 25),     # 2: --surface-alt (#101c19)
    (30, 58, 50),     # 3: --border (#1e3a32)
    (46, 96, 82),     # 4: --border-bright (#2e6052)
    (69, 230, 168),   # 5: --accent (#45e6a8)
    (95, 215, 230),   # 6: --cyan (#5fd7e6)
    (242, 193, 78),   # 7: --inference gold (#f2c14e)
    (240, 250, 246),  # 8: --heading (#f0faf6)
    (215, 231, 224),  # 9: --text (#d7e7e0)
    (132, 164, 152),  # 10: --text-muted (#84a498)
    (20, 42, 35),     # 11: accent-dim fill
    (44, 35, 16),     # 12: gold-dim fill
    (14, 24, 21),     # 13: subtle grid line
]

# Compact 5x7 uppercase + digits + punctuation pixel font (each row is 5 bits MSB..LSB)
_FONT_5X7: dict[str, tuple[int, ...]] = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 0, 0, 0, 0, 0),
    "#": (10, 31, 10, 10, 31, 10, 0),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "%": (25, 26, 4, 4, 11, 19, 0),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "'": (4, 4, 0, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "*": (0, 4, 21, 14, 21, 4, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    ",": (0, 0, 0, 0, 4, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 4, 4),
    "/": (1, 2, 4, 4, 8, 16, 0),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    ":": (0, 4, 4, 0, 4, 4, 0),
    ";": (0, 4, 4, 0, 4, 4, 8),
    "<": (2, 4, 8, 16, 8, 4, 2),
    "=": (0, 0, 31, 0, 31, 0, 0),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "?": (14, 17, 1, 6, 4, 0, 4),
    "@": (14, 17, 23, 21, 23, 16, 14),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (28, 18, 17, 17, 17, 18, 28),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "[": (14, 8, 8, 8, 8, 8, 14),
    "]": (14, 2, 2, 2, 2, 2, 14),
    "_": (0, 0, 0, 0, 0, 0, 31),
    "|": (4, 4, 4, 4, 4, 4, 4),
}


def _to_ascii_upper(text: str) -> str:
    cleaned = (
        str(text or "")
        .replace("\u2014", " - ")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u00b7", "|")
        .replace("\u2192", "->")
    )
    normalised = unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii")
    return " ".join(normalised.upper().split())


def _wrap_text(text: str, max_chars: int, max_lines: int) -> list[str]:
    words = _to_ascii_upper(text).split(" ")
    lines: list[str] = []
    cur = ""
    for word in words:
        if not word:
            continue
        if len(word) > max_chars:
            word = word[: max_chars - 1] + "-"
        candidate = f"{cur} {word}".strip() if cur else word
        if len(candidate) <= max_chars:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
                if len(lines) >= max_lines:
                    cur = ""
                    break
            cur = word
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and len(" ".join(words)) > sum(len(l) for l in lines) + len(lines) - 1:
        tail = lines[-1]
        if len(tail) > 4:
            trimmed = tail[: max_chars - 3]
            if " " in trimmed:
                trimmed = trimmed.rsplit(" ", 1)[0]
            lines[-1] = trimmed.rstrip(" .,-:") + "..."
    return lines


def _fill_rect(buf: bytearray, x0: int, y0: int, w: int, h: int, color: int) -> None:
    x1 = max(0, min(WIDTH, x0 + w))
    y1 = max(0, min(HEIGHT, y0 + h))
    sx = max(0, x0)
    sy = max(0, y0)
    if sx >= x1 or sy >= y1:
        return
    span = bytes([color]) * (x1 - sx)
    for y in range(sy, y1):
        off = y * WIDTH + sx
        buf[off : off + (x1 - sx)] = span


def _stroke_rect(buf: bytearray, x: int, y: int, w: int, h: int, color: int, thickness: int = 2) -> None:
    _fill_rect(buf, x, y, w, thickness, color)
    _fill_rect(buf, x, y + h - thickness, w, thickness, color)
    _fill_rect(buf, x, y, thickness, h, color)
    _fill_rect(buf, x + w - thickness, y, thickness, h, color)


def _draw_text(
    buf: bytearray,
    text: str,
    x: int,
    y: int,
    scale: int,
    color: int,
    tracking: int = 1,
) -> int:
    cx = x
    step = (5 + tracking) * scale
    for ch in _to_ascii_upper(text):
        glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
        for row_idx, bits in enumerate(glyph):
            if bits == 0:
                continue
            py = y + row_idx * scale
            for col_idx in range(5):
                if bits & (1 << (4 - col_idx)):
                    _fill_rect(buf, cx + col_idx * scale, py, scale, scale, color)
        cx += step
    return cx


def _png_chunk(tag: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)


def _encode_indexed_png(buf: bytearray) -> bytes:
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 3, 0, 0, 0)
    plte = b"".join(struct.pack("BBB", r, g, b) for r, g, b in PALETTE)
    raw_rows = bytearray()
    for y in range(HEIGHT):
        raw_rows.append(0)  # filter type 0 (None)
        row_start = y * WIDTH
        raw_rows.extend(buf[row_start : row_start + WIDTH])
    compressed = zlib.compress(bytes(raw_rows), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"PLTE", plte)
        + _png_chunk(b"IDAT", compressed)
        + _png_chunk(b"IEND", b"")
    )


def render_og_card_png(
    *,
    code_id: str,
    kicker: str,
    title: str,
    excerpt: str,
    date_label: str,
    footer_meta: str,
    accent_gold: bool = False,
    signal_bars: int = 0,
) -> bytes:
    """Render a crisp 1200x630 dark-mode orbital OG PNG card using stdlib only."""
    buf = bytearray(WIDTH * HEIGHT)  # index 0 = --bg

    # Subtle orbital graticule background
    for gx in range(60, WIDTH, 60):
        _fill_rect(buf, gx, 0, 1, HEIGHT, 13)
    for gy in range(60, HEIGHT, 60):
        _fill_rect(buf, 0, gy, WIDTH, 1, 13)

    # Outer dossier frame
    pad = 36
    frame_w = WIDTH - pad * 2
    frame_h = HEIGHT - pad * 2
    _fill_rect(buf, pad, pad, frame_w, frame_h, 1)
    accent_idx = 7 if accent_gold else 5
    dim_idx = 12 if accent_gold else 11
    _stroke_rect(buf, pad, pad, frame_w, frame_h, 4, thickness=2)
    _fill_rect(buf, pad, pad, frame_w, 6, accent_idx)

    # Properly mirrored 4-corner HUD brackets
    b_len, b_th, b_off = 24, 3, 6
    # Top-left
    _fill_rect(buf, pad - b_off, pad - b_off, b_len, b_th, accent_idx)
    _fill_rect(buf, pad - b_off, pad - b_off, b_th, b_len, accent_idx)
    # Top-right
    _fill_rect(buf, WIDTH - pad + b_off - b_len, pad - b_off, b_len, b_th, accent_idx)
    _fill_rect(buf, WIDTH - pad + b_off - b_th, pad - b_off, b_th, b_len, accent_idx)
    # Bottom-left
    _fill_rect(buf, pad - b_off, HEIGHT - pad + b_off - b_th, b_len, b_th, accent_idx)
    _fill_rect(buf, pad - b_off, HEIGHT - pad + b_off - b_len, b_th, b_len, accent_idx)
    # Bottom-right
    _fill_rect(buf, WIDTH - pad + b_off - b_len, HEIGHT - pad + b_off - b_th, b_len, b_th, accent_idx)
    _fill_rect(buf, WIDTH - pad + b_off - b_th, HEIGHT - pad + b_off - b_len, b_th, b_len, accent_idx)

    inner_x = pad + 44
    # Top row: Brand & Kicker
    _draw_text(buf, "DIRECTIVE 88-ALPHA", inner_x, pad + 34, scale=3, color=accent_idx)
    _draw_text(buf, kicker, inner_x + 365, pad + 38, scale=2, color=6)

    # Right-aligned date
    date_clean = _to_ascii_upper(date_label)[:24]
    date_w = len(date_clean) * 6 * 2
    _draw_text(buf, date_clean, WIDTH - pad - 44 - date_w, pad + 38, scale=2, color=10)

    # Divider
    _fill_rect(buf, inner_x, pad + 76, frame_w - 88, 2, 3)

    # Coordinate pill
    code_clean = _to_ascii_upper(code_id)[:28]
    pill_w = len(code_clean) * 6 * 3 + 28
    _fill_rect(buf, inner_x, pad + 98, pill_w, 38, dim_idx)
    _stroke_rect(buf, inner_x, pad + 98, pill_w, 38, accent_idx, thickness=2)
    _draw_text(buf, code_clean, inner_x + 14, pad + 107, scale=3, color=accent_idx)

    # Optional corroboration signal meter bars
    if signal_bars > 0:
        bx0 = inner_x + pill_w + 26
        by0 = pad + 104
        for i in range(4):
            bar_h = 10 + i * 5
            bar_col = 5 if i < min(4, signal_bars) else 3
            _fill_rect(buf, bx0 + i * 11, by0 + (26 - bar_h), 7, bar_h, bar_col)
        _draw_text(buf, f"CORROBORATED ({signal_bars})", bx0 + 54, pad + 111, scale=2, color=9)

    # Title (large 5x scale, up to 3 lines)
    title_lines = _wrap_text(title, max_chars=34, max_lines=3)
    ty = pad + 162
    for line in title_lines:
        _draw_text(buf, line, inner_x, ty, scale=5, color=8)
        ty += 48

    # Excerpt box with vertical accent stripe
    box_y = max(ty + 18, pad + 324)
    box_h = min(142, (HEIGHT - pad - 86) - box_y)
    if box_h >= 64 and excerpt.strip():
        _fill_rect(buf, inner_x, box_y, frame_w - 88, box_h, 2)
        _fill_rect(buf, inner_x, box_y, 5, box_h, 7 if "[INFERENCE]" in excerpt.upper() or accent_gold else 6)
        max_ex_lines = 4 if box_h >= 120 else 3
        ex_lines = _wrap_text(excerpt, max_chars=74, max_lines=max_ex_lines)
        ey = box_y + 18
        for line in ex_lines:
            _draw_text(buf, line, inner_x + 22, ey, scale=2, color=9)
            ey += 26

    # Footer bar
    foot_y = HEIGHT - pad - 56
    _fill_rect(buf, inner_x, foot_y - 16, frame_w - 88, 2, 3)
    _draw_text(buf, "DIRECTIVE88.ORG", inner_x, foot_y, scale=2, color=accent_idx)
    meta_clean = _to_ascii_upper(footer_meta)[:44]
    meta_w = len(meta_clean) * 6 * 2
    _draw_text(buf, meta_clean, WIDTH - pad - 44 - meta_w, foot_y, scale=2, color=10)

    return _encode_indexed_png(buf)


def generate_og_cards(
    archive_index: dict[str, Any],
    directorate_index: dict[str, Any] | None,
    og_dir: Path,
    slug_fn: Any,
    recent_entry_limit: int = 40,
) -> tuple[set[str], set[str]]:
    """Generate per-page PNG OG cards for recent entries and all Directorate dossiers.

    Returns (entry_slugs_with_og, directorate_slugs_with_og).
    """
    entry_og_dir = og_dir / "entry"
    dir_og_dir = og_dir / "directorate"
    entry_og_dir.mkdir(parents=True, exist_ok=True)
    dir_og_dir.mkdir(parents=True, exist_ok=True)

    entry_slugs: set[str] = set()
    entries = list(archive_index.get("entries", []))[:recent_entry_limit]
    for entry in entries:
        eid = str(entry.get("id", "")).strip()
        if not eid:
            continue
        slug = str(slug_fn(eid))
        kind = str(entry.get("kind", "historical"))
        kicker = {
            "live": "LIVE FIELD INTERCEPT",
            "daily_digest": "DAILY PLANETARY DIGEST",
            "internal_log": "OBSERVER INTERNAL LOG",
            "protocol": "FOUNDING PROTOCOL",
        }.get(kind, "FIELD INTERCEPT ARCHIVE")
        paras = [p.strip() for p in str(entry.get("body", "")).split("\n\n") if p.strip()]
        inf = next((p for p in paras if p.startswith("[Inference]")), paras[0] if paras else "")
        sigs = entry.get("signals") or []
        png_bytes = render_og_card_png(
            code_id=eid,
            kicker=kicker,
            title=str(entry.get("title", eid)),
            excerpt=inf,
            date_label=str(entry.get("date_range") or entry.get("date") or ""),
            footer_meta="29 GLOBAL NEWSROOMS | VERIFIED SIGNALS",
            accent_gold=(kind in ("internal_log", "daily_digest")),
            signal_bars=len(sigs),
        )
        out_path = entry_og_dir / f"{slug}.png"
        if not out_path.is_file() or out_path.read_bytes() != png_bytes:
            out_path.write_bytes(png_bytes)
        entry_slugs.add(slug)

    # Prune stale entry OG cards outside the active window so site/ stays compact
    for existing in entry_og_dir.glob("*.png"):
        if existing.stem not in entry_slugs:
            existing.unlink(missing_ok=True)

    dir_slugs: set[str] = set()
    briefings = list(directorate_index.get("briefings", [])) if directorate_index else []
    for b in briefings:
        bid = str(b.get("briefingId", "")).strip()
        if not bid:
            continue
        slug = str(slug_fn(bid))
        drift = b.get("driftIndex")
        logs_n = int(b.get("logsAnalysed") or 0)
        foot = f"DIRECTORATE BRIEFING | {logs_n} LOGS" + (f" | DRIFT {drift}" if drift is not None else "")
        png_bytes = render_og_card_png(
            code_id=bid,
            kicker=str(b.get("cycle", "DIRECTORATE BRIEFING")),
            title=str(b.get("title", bid)),
            excerpt=str(b.get("thesis", "")),
            date_label=str(b.get("date", "")),
            footer_meta=foot,
            accent_gold=True,
            signal_bars=0,
        )
        out_path = dir_og_dir / f"{slug}.png"
        if not out_path.is_file() or out_path.read_bytes() != png_bytes:
            out_path.write_bytes(png_bytes)
        dir_slugs.add(slug)

    return entry_slugs, dir_slugs
