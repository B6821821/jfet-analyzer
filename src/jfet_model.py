"""JFET DC model (N-channel, Shockley equation).

Units convention (used consistently across the project):
- current: mA
- voltage: V
- resistance: kOhm
Because V = mA * kOhm, no hidden unit conversion is needed.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JFETParams:
    idss_ma: float
    vp_v: float  # must be negative for N-channel JFET in this lab convention


def validate_jfet_params(idss_ma: float, vp_v: float) -> None:
    if not isinstance(idss_ma, (int, float)) or not isinstance(vp_v, (int, float)):
        raise ValueError("IDSS and VP must be numeric values.")
    if idss_ma <= 0:
        raise ValueError(f"IDSS must be > 0 mA (got {idss_ma}).")
    if vp_v >= 0:
        raise ValueError(
            f"VP (VGS(off)) must be < 0 V for an N-channel JFET in this lab (got {vp_v})."
        )


def shockley_id_ma(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return drain current ID (mA) from Shockley equation.

    Valid model range: VP <= VGS <= 0 V.
    Cutoff: VGS <= VP -> ID = 0.
    Invalid for this lab: VGS > 0.
    """
    validate_jfet_params(idss_ma, vp_v)
    if not isinstance(vgs_v, (int, float)):
        raise ValueError("VGS must be a numeric value.")
    if vgs_v > 0:
        raise ValueError(
            f"VGS={vgs_v} V is outside this lab model (must be <= 0 V for N-channel self-bias context)."
        )
    if vgs_v <= vp_v:
        return 0.0
    ratio = 1.0 - (vgs_v / vp_v)
    return float(idss_ma * ratio * ratio)


def transfer_curve(
    idss_ma: float,
    vp_v: float,
    points: int = 101,
) -> list[dict[str, float]]:
    """Generate transfer-curve samples from VP to 0 V."""
    validate_jfet_params(idss_ma, vp_v)
    if points < 2:
        raise ValueError("points must be >= 2")
    step = (0.0 - vp_v) / (points - 1)
    rows: list[dict[str, float]] = []
    for i in range(points):
        vgs = vp_v + i * step
        # clamp floating-point drift
        if i == points - 1:
            vgs = 0.0
        id_ma = shockley_id_ma(idss_ma, vp_v, vgs)
        rows.append({"vgs_v": float(vgs), "id_ma": float(id_ma)})
    return rows


def format_transfer_table(idss_ma: float, vp_v: float) -> str:
    """Small human-readable table for key transfer points."""
    key_vgs = [0.0, vp_v / 2.0, vp_v]
    lines = [f"Transfer (N-channel JFET): IDSS={idss_ma:.3f} mA, VP={vp_v:.3f} V"]
    lines.append("VGS (V)    ID (mA)    Note")
    for vgs in key_vgs:
        id_ma = shockley_id_ma(idss_ma, vp_v, vgs)
        note = "VGS=0 => ID=IDSS" if vgs == 0 else ("cutoff boundary" if vgs == vp_v else "Shockley")
        lines.append(f"{vgs:>7.3f}    {id_ma:>7.3f}    {note}")
    return "\n".join(lines)
