"""HeyEddi Code Review mark: a lowercase "e" that is also a magnifying lens.

The red bar is the line under review. Its 45 degree ends and the two grip cuts on the handle are the hidden "//" (a code comment,
and Eddi's shout lines). Detail version for large sizes, simple version for 64 px and below.
Everything is built from numbers so it can be checked: ring modulation, handle taper, ink traps, 45 degree cuts.
"""
import math

CX = CY = 170.0


def _pt(a, rr, cx=CX, cy=CY):
    return cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a))


def mark_body(ink: str, red: str, detail: bool = True, uid: str = "m", bar_id: str | None = None) -> str:
    shift = 5 if detail else 16  # centres the finished mark in the 400 x 400 box
    if detail:
        R, icx, icy, ir = 134.0, 172.0, 164.0, 86.0   # outer ring, inner circle shifted up: heavier at the bottom, like type
        bh, w0, w1, u1, ch = 44.0, 48.0, 48.0, 236.0, 10.0
    else:
        R, icx, icy, ir = 136.0, 170.0, 168.0, 80.0
        bh, w0, w1, u1, ch = 54.0, 56.0, 56.0, 204.0, 8.0
    ring = (f'<path fill-rule="evenodd" fill="{ink}" d="M{CX-R:.1f} {CY:.1f}a{R} {R} 0 1 0 {2*R:.1f} 0a{R} {R} 0 1 0 {-2*R:.1f} 0z '
            f'M{icx-ir:.1f} {icy:.1f}a{ir} {ir} 0 1 0 {2*ir:.1f} 0a{ir} {ir} 0 1 0 {-2*ir:.1f} 0z"/>')
    u0 = 96.0
    handle = (f'<g transform="translate({CX} {CY}) rotate(45)"><path fill="{ink}" d="M{u0} {-w0/2} L{u1-ch-0} {-w1/2} L{u1} {-w1/2+ch} '
              f'L{u1} {w1/2-ch} L{u1-ch} {w1/2} L{u0} {w0/2}z"/></g>')
    # ring mask: the opening of the "e" (8 to 45 degrees; the handle covers the rest)
    ax, ay = _pt(8, 420); bx, by = _pt(45, 420)
    wedge = f'<path fill="#000" d="M{CX} {CY} L{ax:.1f} {ay:.1f} L{bx:.1f} {by:.1f}z"/>'
    grips = ''
    if detail:
        grips = ''.join(f'<rect x="{u-3.5}" y="-44" width="7" height="88" fill="#000"/>' for u in (126, 158))
    loc = f'<g transform="translate({CX} {CY}) rotate(45)">'
    def mk(i, inner):
        return (f'<mask id="{uid}{i}" maskUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="500">'
                f'<rect x="-50" y="-50" width="500" height="500" fill="#fff"/>{inner}</mask>')
    half = math.sqrt(R * R - (bh / 2) ** 2)
    y0, y1 = CY - bh / 2, CY + bh / 2
    term = f'<path fill="#000" d="M{CX+half-bh*0.5:.1f} {y1:.1f} L{CX+half:.1f} {y0:.1f} L{CX+half+30:.1f} {y0:.1f} L{CX+half+30:.1f} {y1:.1f}z"/>'
    mask = mk('r', wedge + term) + mk('h', loc + grips + '</g>' if detail else '')
    idattr = f' id="{bar_id}"' if bar_id else ''
    bar = (f'<path{idattr} fill="{red}" d="M{CX-half:.1f} {y1:.1f} L{CX-half+bh*0.5:.1f} {y0:.1f} L{CX+half:.1f} {y0:.1f} L{CX+half-bh*0.5:.1f} {y1:.1f}z"/>')
    return f'<g transform="translate({shift} {shift})"><defs>{mask}</defs><g mask="url(#{uid}r)">{ring}</g><g mask="url(#{uid}h)">{handle}</g>{bar}</g>'
