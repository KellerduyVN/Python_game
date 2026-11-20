"""Text wrapping and formatting utilities for RPG UI rendering."""
from __future__ import annotations

import pygame


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    """Break text into lines that strictly fit within max_width using the given pygame font.
    Handles Vietnamese diacritics, punctuation, and breaks unbroken tokens that exceed max_width.
    """
    if max_width <= 20:
        return [str(text)]
    lines: list[str] = []
    for paragraph in str(text).splitlines() or [""]:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = ""
        for w in words:
            # Handle exceptionally long words/tokens that exceed max_width by themselves
            if font.size(w)[0] > max_width:
                if cur:
                    lines.append(cur)
                    cur = ""
                sub_w = ""
                for char in w:
                    if font.size(sub_w + char)[0] > max_width:
                        lines.append(sub_w)
                        sub_w = char
                    else:
                        sub_w += char
                cur = sub_w
                continue

            candidate = f"{cur} {w}".strip() if cur else w
            if cur and font.size(candidate)[0] > max_width:
                lines.append(cur)
                cur = w
            else:
                cur = candidate
        if cur:
            lines.append(cur)
    return lines or [""]
