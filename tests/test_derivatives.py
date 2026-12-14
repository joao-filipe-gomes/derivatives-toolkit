import sys, pathlib
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fx import counter_price, forward_equilibrium, hedged_foreign_loan, roll_forward
from futures import margin_account
from options import breakeven_spot, compare, forward_result, put_net_result
from swaps import fixed_to_floating_spread, floating_to_fixed, swap_ask, swap_bid


# --- FX forwards ---
def test_forward_equilibrium_formula():
    assert forward_equilibrium(1.0850, 0.045, 0.03, 6) == pytest.approx(1.0850 * (1 + 0.045 / 2) / (1 + 0.03 / 2))


def test_forward_equal_rates_gives_spot_and_full_year_default():
    assert forward_equilibrium(1.2, 0.03, 0.03) == pytest.approx(1.2)
    assert forward_equilibrium(1.0, 0.05, 0.0) == pytest.approx(1.05)


def test_margin_direction():
    assert counter_price(1.10, 0.002, client_sells_base=True) == pytest.approx(1.098)
    assert counter_price(1.10, 0.002, client_sells_base=False) == pytest.approx(1.102)


def test_hedged_loan_hand_calculation():
    h = hedged_foreign_loan(2_000_000, 1.0850, 0.05, 0.045, 0.03, 0.002, months=6, home_loan_rate=0.038)
    nominal = 2_000_000 * 1.0850
    repay = nominal * (1 + 0.05 / 2)
    fwd = 1.0850 * (1 + 0.045 / 2) / (1 + 0.03 / 2) - 0.002
    assert h["quote_nominal"] == pytest.approx(nominal)
    assert h["quote_repayment"] == pytest.approx(repay)
    assert h["forward_counter"] == pytest.approx(fwd)
    assert h["home_cost"] == pytest.approx(repay / fwd)
    assert h["saving_vs_direct_loan"] == pytest.approx(2_000_000 * (1 + 0.038 / 2) - repay / fwd)


def test_forward_spot_can_differ_from_loan_spot():
    a = hedged_foreign_loan(1_000_000, 1.10, 0.04, 0.04, 0.03, 0.001)
    b = hedged_foreign_loan(1_000_000, 1.10, 0.04, 0.04, 0.03, 0.001, forward_spot=1.09)
    assert b["forward_equilibrium"] < a["forward_equilibrium"]
    assert b["quote_repayment"] == pytest.approx(a["quote_repayment"])


def test_roll_forward_flows():
    r = roll_forward(500_000, 1.0800, 1.0900, 1.0950)
    assert r["net_cost"] == pytest.approx(500_000 / 1.08 - 500_000 / 1.09 + 500_000 / 1.095)
    assert r["cost_of_cancelling"] == pytest.approx(500_000 / 1.08 - 500_000 / 1.09)
    assert r["effective_rate"] == pytest.approx(500_000 / r["net_cost"])


def test_roll_forward_at_unchanged_rate_keeps_the_rate():
    assert roll_forward(100_000, 1.2, 1.2, 1.2)["effective_rate"] == pytest.approx(1.2)


# --- futures ---
def test_margin_account_long_and_short_are_mirrors():
    long_ = margin_account([50, 48], 10_000, 1000, "long")
    short = margin_account([50, 48], 10_000, 1000, "short")
    assert long_[-1]["balance"] == pytest.approx(8_000)
    assert short[-1]["balance"] == pytest.approx(12_000)


def test_margin_call_tops_up_to_initial_margin():
    rows = margin_account([100, 98, 95, 91], 2000, 100, "long", maintenance=1500)
    assert [r["margin_call"] for r in rows] == [0, 0, 0, pytest.approx(900)]
    assert rows[2]["balance"] == pytest.approx(1500)        # exactly at maintenance: no call
    assert rows[3]["balance"] == pytest.approx(2000)


def test_no_margin_call_without_maintenance_level():
    rows = margin_account([100, 50], 2000, 100, "long")
    assert rows[-1]["balance"] == pytest.approx(-3000) and rows[-1]["margin_call"] == 0


def test_invalid_position():
    with pytest.raises(ValueError):
        margin_account([1, 2], 100, 1, "flat")


# --- swaps ---
def test_swap_bid_ask():
    assert swap_ask(0.032, 0.0025) == pytest.approx(0.0345)
    assert swap_bid(0.032, 0.0025) == pytest.approx(0.0295)


def test_floating_to_fixed_and_back():
    assert floating_to_fixed(0.012, 0.032, 0.0025) == pytest.approx(0.0465)
    assert fixed_to_floating_spread(0.05, 0.032, 0.0025) == pytest.approx(0.0205)


# --- options vs forward ---
def test_put_net_result():
    assert put_net_result(1.10, 0.04, 1.00) == pytest.approx(0.06)
    assert put_net_result(1.10, 0.04, 1.30) == pytest.approx(-0.04)


def test_breakeven_is_forward_plus_premium():
    assert breakeven_spot(1.10, 0.04, 1.10) == pytest.approx(1.14)
    rows = {r["spot"]: r["better"] for r in compare(1.10, 0.04, 1.10, [1.00, 1.14, 1.20])}
    assert rows[1.00] == "forward" and rows[1.14] == "indifferent" and rows[1.20] == "put"


def test_breakeven_none_when_put_always_better():
    assert breakeven_spot(1.20, 0.04, 1.10) is None
    assert all(r["better"] == "put" for r in compare(1.20, 0.04, 1.10, [0.9, 1.1, 1.3]))


def test_forward_result():
    assert forward_result(1.10, 1.25) == pytest.approx(-0.15)
