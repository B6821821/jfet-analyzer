"""Self-bias DC analysis for N-channel JFET.

Circuit assumptions (Lab 05):
- Gate grounded through RG => VG ~ 0 V (IG ~ 0)
- Source resistor RS to ground => VS = ID * RS
- Therefore VGS = VG - VS = -ID * RS

Units: mA, kOhm, V.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .jfet_model import shockley_id_ma, validate_jfet_params


@dataclass
class SelfBiasResult:
    valid: bool
    status: str
    region: str
    idq_ma: float | None
    vgsq_v: float | None
    vdsq_v: float | None
    vd_v: float | None
    vs_v: float | None
    vp_v: float
    idss_ma: float
    vdd_v: float
    rd_kohm: float
    rs_kohm: float
    message: str

    def to_dict(self) -> dict:
        return asdict(self)


def _validate_bias_inputs(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float) -> None:
    validate_jfet_params(idss_ma, vp_v)
    for name, value in [("VDD", vdd_v), ("RD", rd_kohm), ("RS", rs_kohm)]:
        if not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric.")
    if vdd_v <= 0:
        raise ValueError(f"VDD must be > 0 V (got {vdd_v}).")
    if rd_kohm < 0:
        raise ValueError(f"RD must be >= 0 kOhm (got {rd_kohm}).")
    if rs_kohm <= 0:
        raise ValueError(f"RS must be > 0 kOhm for self-bias (got {rs_kohm}).")


def solve_self_bias(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float) -> SelfBiasResult:
    """Solve Q-point by intersecting Shockley curve and self-bias load line.

    Load line: VGS = -ID*RS  (from circuit)
    Device:    ID  = IDSS*(1 - VGS/VP)^2 (Shockley, valid VP<=VGS<=0)
    We solve f(ID)=IDSS*(1 - (-ID*RS)/VP)^2 - ID = 0 on [0, IDSS].
    """
    _validate_bias_inputs(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)

    def f(id_ma: float) -> float:
        vgs = -id_ma * rs_kohm
        return shockley_id_ma(idss_ma, vp_v, vgs) - id_ma

    lo, hi = 0.0, float(idss_ma)
    f_lo, f_hi = f(lo), f(hi)
    # f(0)=IDSS>0 (since VGS=0), f(IDSS) is usually negative => root exists.
    root = None
    if abs(f_lo) < 1e-9:
        root = lo
    elif abs(f_hi) < 1e-9:
        root = hi
    elif f_lo * f_hi <= 0:
        for _ in range(120):
            mid = (lo + hi) / 2.0
            f_mid = f(mid)
            if abs(f_mid) < 1e-9 or (hi - lo) < 1e-9:
                root = mid
                break
            if f_lo * f_mid < 0:
                hi, f_hi = mid, f_mid
            else:
                lo, f_lo = mid, f_mid
        if root is None:
            root = (lo + hi) / 2.0

    if root is None:
        return SelfBiasResult(
            valid=False, status="NO_PHYSICAL_ROOT", region="Unknown",
            idq_ma=None, vgsq_v=None, vdsq_v=None, vd_v=None, vs_v=None,
            vp_v=vp_v, idss_ma=idss_ma, vdd_v=vdd_v, rd_kohm=rd_kohm, rs_kohm=rs_kohm,
            message=(
                "No physical root found in 0 <= ID <= IDSS with VP <= VGS <= 0. "
                "Check parameters/model assumptions."
            ),
        )

    idq = float(root)
    vgsq = -idq * rs_kohm
    vs = idq * rs_kohm
    vd = vdd_v - idq * rd_kohm
    vdsq = vd - vs

    # physical/model checks
    if not (vp_v <= vgsq <= 0.0 + 1e-9):
        return SelfBiasResult(
            valid=False, status="OUT_OF_MODEL_RANGE", region="Out of Shockley range",
            idq_ma=idq, vgsq_v=vgsq, vdsq_v=vdsq, vd_v=vd, vs_v=vs,
            vp_v=vp_v, idss_ma=idss_ma, vdd_v=vdd_v, rd_kohm=rd_kohm, rs_kohm=rs_kohm,
            message="Solved root is outside VP <= VGS <= 0; model not applicable.",
        )

    saturation_limit = vgsq - vp_v  # VDS >= VGS - VP for N-channel JFET saturation
    if vdsq < saturation_limit - 1e-9:
        return SelfBiasResult(
            valid=False,
            status="WARNING_NOT_SATURATION",
            region="Ohmic/triode or model-not-applicable (VDS too small)",
            idq_ma=idq, vgsq_v=vgsq, vdsq_v=vdsq, vd_v=vd, vs_v=vs,
            vp_v=vp_v, idss_ma=idss_ma, vdd_v=vdd_v, rd_kohm=rd_kohm, rs_kohm=rs_kohm,
            message=(
                f"WARNING: VDS={vdsq:.4f} V < VGS-VP={saturation_limit:.4f} V. "
                "Shockley saturation assumption is not satisfied; Q-point is not reliable."
            ),
        )

    return SelfBiasResult(
        valid=True,
        status="OK",
        region="Saturation (Shockley model applicable)",
        idq_ma=idq, vgsq_v=vgsq, vdsq_v=vdsq, vd_v=vd, vs_v=vs,
        vp_v=vp_v, idss_ma=idss_ma, vdd_v=vdd_v, rd_kohm=rd_kohm, rs_kohm=rs_kohm,
        message="Physical Q-point found (root in VP<=VGS<=0 and saturation condition satisfied).",
    )


def format_self_bias(result: SelfBiasResult) -> str:
    lines = [
        "Self-Bias (N-channel JFET)",
        f"Inputs: VDD={result.vdd_v:.3f} V, RD={result.rd_kohm:.3f} kOhm, RS={result.rs_kohm:.3f} kOhm, IDSS={result.idss_ma:.3f} mA, VP={result.vp_v:.3f} V",
        f"Status: {result.status}",
        f"Region: {result.region}",
    ]
    if result.idq_ma is not None:
        lines += [
            f"IDQ  = {result.idq_ma:.4f} mA",
            f"VGSQ = {result.vgsq_v:.4f} V",
            f"VS   = {result.vs_v:.4f} V",
            f"VD   = {result.vd_v:.4f} V",
            f"VDSQ = {result.vdsq_v:.4f} V",
            f"Check VGS-VP = {(result.vgsq_v - result.vp_v):.4f} V (need VDS >= this for saturation)",
        ]
    lines.append(f"Note: {result.message}")
    return "\n".join(lines)
