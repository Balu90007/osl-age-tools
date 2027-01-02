"""Command-line interface: osl-age {age,dose-rate,batch}."""

from __future__ import annotations

import argparse
import csv
import sys

from .core import dose_rate, luminescence_age


def _age(args: argparse.Namespace) -> int:
    r = luminescence_age(args.de, args.de_err, args.dose_rate, args.dose_rate_err)
    print(f"Age = {r.age_ka:.3f} +/- {r.uncertainty_ka:.3f} ka "
          f"({r.relative_uncertainty_percent:.1f}% relative, 1 sigma)")
    return 0


def _dose_rate(args: argparse.Namespace) -> int:
    r = dose_rate(
        args.alpha, args.beta, args.gamma, args.cosmic,
        a_value=args.a_value,
        alpha_attenuation=args.alpha_attenuation,
        beta_attenuation=args.beta_attenuation,
        gamma_attenuation=args.gamma_attenuation,
        alpha_uncertainty=args.alpha_err,
        beta_uncertainty=args.beta_err,
        gamma_uncertainty=args.gamma_err,
        cosmic_uncertainty=args.cosmic_err,
        water_content=args.water_content,
    )
    for name, value in r.components_gy_per_ka.items():
        print(f"{name:7s} {value:.4f} Gy/ka")
    print(f"total   {r.total_gy_per_ka:.4f} +/- {r.uncertainty_gy_per_ka:.4f} Gy/ka")
    return 0


def _batch(args: argparse.Namespace) -> int:
    with open(args.input, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out_rows = []
    for row in rows:
        r = luminescence_age(
            float(row["de_gy"]), float(row["de_err_gy"]),
            float(row["dose_rate_gy_per_ka"]),
            float(row["dose_rate_err_gy_per_ka"]),
        )
        out_rows.append({
            "sample": row.get("sample", ""),
            "age_ka": f"{r.age_ka:.4f}",
            "uncertainty_ka": f"{r.uncertainty_ka:.4f}",
            "relative_uncertainty_percent": f"{r.relative_uncertainty_percent:.2f}",
        })
    with open(args.output, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0]) if out_rows else
                                ["sample", "age_ka", "uncertainty_ka",
                                 "relative_uncertainty_percent"])
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"Wrote {len(out_rows)} ages to {args.output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osl-age", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("age", help="age from De and dose rate")
    p.add_argument("--de", type=float, required=True, help="equivalent dose, Gy")
    p.add_argument("--de-err", type=float, default=0.0)
    p.add_argument("--dose-rate", type=float, required=True, help="Gy/ka")
    p.add_argument("--dose-rate-err", type=float, default=0.0)
    p.set_defaults(func=_age)

    p = sub.add_parser("dose-rate", help="sum dose-rate components")
    for name in ("alpha", "beta", "gamma", "cosmic"):
        p.add_argument(f"--{name}", type=float, default=0.0)
        p.add_argument(f"--{name}-err", type=float, default=0.0)
    p.add_argument("--a-value", type=float, default=0.04)
    p.add_argument("--alpha-attenuation", type=float, default=1.0)
    p.add_argument("--beta-attenuation", type=float, default=1.0)
    p.add_argument("--gamma-attenuation", type=float, default=1.0)
    p.add_argument("--water-content", type=float, default=None,
                   help="W = water mass / dry mass (0.15 = 15%%); applies "
                        "Zimmerman (1971) water attenuation to the dry "
                        "alpha/beta/gamma components")
    p.set_defaults(func=_dose_rate)

    p = sub.add_parser("batch", help="CSV batch ages")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(func=_batch)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
