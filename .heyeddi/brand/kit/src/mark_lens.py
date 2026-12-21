"""HeyEddi Code Review mark: a lowercase "e" that is also a magnifying lens, drawn the way a person would.

Two tools only: an ink pen (one weight, round ends, round joins) draws the "e" in one stroke and the handle in a second stroke
that overlaps the first, so the ink joins without a seam. A red highlighter band is laid first, slightly tilted and a little too long,
and the ink goes over it: the red is the line under review. No boolean cuts, no masks.
"""
import math

CX = CY = 170.0


def mark_body(ink: str, red: str, detail: bool = True, uid: str = "m", bar_id: str | None = None) -> str:
    r, pen, band, hl = (104.0, 44.0, 84.0, 124.0) if detail else (104.0, 54.0, 92.0, 118.0)  # ring radius, pen, marker, handle length
    shift = 3 if detail else 0
    x0, x1 = CX - r, CX + r
    px, py = CX + r * math.cos(math.radians(45)), CY + r * math.sin(math.radians(45))
    ex, ey = px + hl * math.cos(math.radians(45)), py + hl * math.sin(math.radians(45))
    # the e in one stroke: crossbar left to right, then up over the top, down the left side, round the bottom, and stop at 45 degrees
    e = (f'M{x0:.1f} {CY:.1f} H{x1:.1f} A{r} {r} 0 1 0 {px:.1f} {py:.1f}')
    handle = f'M{px:.1f} {py:.1f} L{ex:.1f} {ey:.1f}'
    idattr = f' id="{bar_id}"' if bar_id else ''
    # marker: laid first, tilted a little, flat ends, longer than the ink on both sides
    marker = f'<path{idattr} d="M{x0-30:.1f} {CY+9:.1f} L{x1+30:.1f} {CY-7:.1f}" stroke="{red}" stroke-width="{band}" fill="none" stroke-linecap="butt"/>'
    ink_paths = (f'<path d="{e}" stroke="{ink}" stroke-width="{pen}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<path d="{handle}" stroke="{ink}" stroke-width="{pen}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<g transform="translate({shift} {shift})">{marker}{ink_paths}</g>'
