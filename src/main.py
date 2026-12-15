"""CLI for JFET Analyzer (Lab 05).

Examples:
  python -m src.main transfer --idss 8 --vp -4
  python -m src.main self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
  python -m src.main demo
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .jfet_model import format_transfer_table, transfer_curve, validate_jfet_params
from .self_bias import format_self_bias, solve_self_bias


def _plot_transfer(rows: list[dict[str, float]], idss_ma: float, vp_v: float, out_path: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = [r["vgs_v"] for r in rows]
    y = [r["id_ma"] for r in rows]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(x, y, color="#07766e", linewidth=2, label="Shockley model")
    # key points
    for vgs in [0.0, vp_v / 2.0, vp_v]:
        # compute y on curve
        from .jfet_model import shockley_id_ma

        ax.plot(vgs, shockley_id_ma(idss_ma, vp_v, vgs), "o", color="#a65a2c")
    ax.set_title("N-channel JFET Transfer Characteristic (DC)")
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.set_xlim(min(x), max(x))
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path


def cmd_transfer(args: argparse.Namespace) -> int:
    validate_jfet_params(args.idss, args.vp)
    rows = transfer_curve(args.idss, args.vp, points=args.points)
    print(format_transfer_table(args.idss, args.vp))
    print(f"Samples: {len(rows)} points from VGS={rows[0]['vgs_v']:.3f} V to {rows[-1]['vgs_v']:.3f} V")
    out = _plot_transfer(rows, args.idss, args.vp, Path(args.out))
    print(f"Plot saved: {out}")
    return 0


def cmd_self_bias(args: argparse.Namespace) -> int:
    result = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
    print(format_self_bias(result))
    return 0 if result.valid else 2


def cmd_demo(args: argparse.Namespace) -> int:
    print("=== DEMO: Transfer (J1/J2/J3 reference values) ===")
    cmd_transfer(argparse.Namespace(idss=8.0, vp=-4.0, points=101, out="outputs/transfer_curve.png"))
    print("\n=== DEMO: Self-Bias normal (J4) ===")
    cmd_self_bias(argparse.Namespace(vdd=15.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0))
    print("\n=== DEMO: Self-Bias low VDD (J5, expect WARNING) ===")
    cmd_self_bias(argparse.Namespace(vdd=6.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="jfet-analyzer", description="N-channel JFET transfer & self-bias analyzer (CLI)")
    sub = p.add_subparsers(dest="command", required=True)

    t = sub.add_parser("transfer", help="Plot/print transfer characteristic")
    t.add_argument("--idss", type=float, required=True, help="IDSS in mA (>0)")
    t.add_argument("--vp", type=float, required=True, help="VP=VGS(off) in V (must be < 0)")
    t.add_argument("--points", type=int, default=101, help="number of sample points")
    t.add_argument("--out", default="outputs/transfer_curve.png", help="output plot path")
    t.set_defaults(func=cmd_transfer)

    s = sub.add_parser("self-bias", help="Solve self-bias Q-point")
    s.add_argument("--vdd", type=float, required=True, help="VDD in V")
    s.add_argument("--rd", type=float, required=True, help="RD in kOhm")
    s.add_argument("--rs", type=float, required=True, help="RS in kOhm (>0)")
    s.add_argument("--idss", type=float, required=True, help="IDSS in mA (>0)")
    s.add_argument("--vp", type=float, required=True, help="VP=VGS(off) in V (<0)")
    s.set_defaults(func=cmd_self_bias)

    d = sub.add_parser("demo", help="Run recommended J1/J4/J5 demo")
    d.set_defaults(func=cmd_demo)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ValueError as e:
        print(f"INPUT ERROR: {e}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
