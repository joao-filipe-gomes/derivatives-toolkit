"""Demo with fictional numbers: python src/run.py [--chart docs/put_vs_forward.png]"""
import argparse

from fx import counter_price, forward_equilibrium, hedged_foreign_loan, roll_forward
from futures import margin_account
from options import breakeven_spot, compare, forward_result, put_net_result
from swaps import fixed_to_floating_spread, floating_to_fixed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chart", default=None)
    a = ap.parse_args()

    print("1) FX forward with the bank margin (EUR/USD 1.0850, USD 4.50%, EUR 3.00%, 6 months, margin 0.0020)")
    eq = forward_equilibrium(1.0850, r_quote=0.045, r_base=0.03, months=6)
    print(f"   equilibrium {eq:.5f} | client sells EUR {counter_price(eq, 0.002, True):.5f} | client buys EUR {counter_price(eq, 0.002, False):.5f}")

    print("2) USD loan hedged with a forward vs a direct EUR loan (EUR 2,000,000, USD loan 5.00%, EUR loan 3.80%)")
    h = hedged_foreign_loan(2_000_000, 1.0850, 0.05, 0.045, 0.03, 0.002, months=6, home_loan_rate=0.038)
    print(f"   cost in EUR {h['home_cost']:,.0f} vs direct loan {h['home_cost_direct_loan']:,.0f} -> saving {h['saving_vs_direct_loan']:,.0f}")

    print("3) Extending a forward (buy USD 500,000): cancel at 1.0900, new forward at 1.0950, bank proposal 1.0940")
    r = roll_forward(500_000, 1.0800, 1.0900, 1.0950)
    print(f"   own means: effective rate {r['effective_rate']:.5f} (cost {r['net_cost']:,.0f} EUR) | bank proposal cost {500_000 / 1.0940:,.0f} EUR")

    print("4) Futures margin account (long, price 100 -> 98 -> 95 -> 91, contract size 100, initial 2,000, maintenance 1,500)")
    for row in margin_account([100, 98, 95, 91], 2000, 100, "long", maintenance=1500):
        print(f"   price {row['price']:>5} | P/L {row['pnl']:>7.0f} | margin call {row['margin_call']:>6.0f} | balance {row['balance']:>6.0f}")

    print("5) IRS: loan Euribor + 1.20%, swap equilibrium 3.20%, margin 0.25%")
    print(f"   buy IRS -> fixed {floating_to_fixed(0.012, 0.032, 0.0025):.4%} | fixed 5.00% loan + sell IRS -> Euribor + {fixed_to_floating_spread(0.05, 0.032, 0.0025):.4%}")

    print("6) Put vs forward (strike = forward = 1.10, premium 0.04)")
    be = breakeven_spot(1.10, 0.04, 1.10)
    print(f"   the put only beats the forward if spot at maturity is above {be:.2f}")
    for row in compare(1.10, 0.04, 1.10, [1.00, 1.10, 1.14, 1.20]):
        print(f"   spot {row['spot']:.2f}: put {row['put_result']:+.3f} | forward {row['forward_result']:+.3f} -> {row['better']}")

    if a.chart:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        spots = np.linspace(0.95, 1.30, 200)
        fig, ax = plt.subplots(figsize=(8, 4.2))
        ax.plot(spots, [put_net_result(1.10, 0.04, s) for s in spots], color="#005966", label="Put (after premium)")
        ax.plot(spots, [forward_result(1.10, s) for s in spots], color="#7030A0", label="Forward")
        ax.axvline(be, color="#5D8D6C", linestyle="--", label=f"Break-even spot {be:.2f}")
        ax.axhline(0, color="grey", linewidth=0.6)
        ax.set_xlabel("Spot at maturity")
        ax.set_ylabel("Result per unit")
        ax.set_title("Put option vs forward (fictional numbers)")
        ax.grid(alpha=0.25)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(a.chart, dpi=130)


if __name__ == "__main__":
    main()
