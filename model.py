"""Seven-year cash flow model for a proposed Costco meal-prep line.

A Python rebuild of the capital budgeting workbook from a UCF team strategy project.
Every input is a case assumption or projection, not Costco data. Dollars throughout.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

HURDLE = 0.20
YEARS = 7
WAREHOUSES = (350, 450, 550, 643, 643, 643, 643)

# Capital cost per warehouse, and program-wide launch costs
KITCHEN_PER_WAREHOUSE = 195_325.40
LICENSING_PER_WAREHOUSE = 9_750.00
RESEARCH = 3_800_000
TECHNOLOGY = 1_200_000
LAUNCH_MARKETING = 1_000_000
WORKING_CAPITAL = 5_000_000  # recovered in year 7


@dataclass(frozen=True)
class Assumptions:
    packs_per_sku_week: float = 40
    pack_price: float = 24.99
    meals_per_day: float = 35
    meal_price: float = 8.99
    growth: float = 0.125
    pack_cogs: float = 0.28
    meal_cogs: float = 0.35
    cannibalization: float = 0.04
    marketing_early: float = 1_000_000  # years 1-2
    marketing_later: float = 400_000  # years 3-7
    skus: int = 8
    staff: int = 3
    wage: float = 32.0
    hours_per_day: float = 8
    benefits: float = 0.30
    upkeep: float = 5_000
    tax: float = 0.35


BASE = Assumptions()

# The workbook's scenario tab. Its selector leaves growth at 12.5% in every case;
# `growth` below is the value the tab displays, applied only by scenario(listed_growth=True).
_WORST = dict(packs_per_sku_week=25, pack_price=21.99, meals_per_day=25, meal_price=7.99, pack_cogs=0.33,
              meal_cogs=0.40, cannibalization=0.07, marketing_early=1_500_000, marketing_later=600_000)
_BEST = dict(packs_per_sku_week=50, pack_price=26.99, meals_per_day=45, meal_price=9.99, pack_cogs=0.24,
             meal_cogs=0.30, cannibalization=0.03, marketing_early=600_000, marketing_later=250_000)
_LISTED_GROWTH = {"worst": 0.07, "base": 0.125, "best": 0.17}


def scenario(name: str, listed_growth: bool = False) -> Assumptions:
    a = replace(BASE, **{"worst": _WORST, "base": {}, "best": _BEST}[name])
    return replace(a, growth=_LISTED_GROWTH[name]) if listed_growth else a


def initial_outflow() -> float:
    """Launch kitchens plus a reserve for every later warehouse, all committed up front."""
    kitchens = (KITCHEN_PER_WAREHOUSE + LICENSING_PER_WAREHOUSE) * WAREHOUSES[-1]
    return kitchens + RESEARCH + TECHNOLOGY + LAUNCH_MARKETING + WORKING_CAPITAL


def cash_flows(a: Assumptions = BASE) -> list[float]:
    """Year 0 to year 7."""
    flows = [-initial_outflow()]
    for i, n in enumerate(WAREHOUSES):
        volume = (1 + a.growth) ** i
        packs = n * a.skus * a.packs_per_sku_week * a.pack_price * 52 * volume
        meals = n * a.meals_per_day * a.meal_price * 365 * volume
        cogs = packs * a.pack_cogs + meals * a.meal_cogs
        displaced = (packs + meals) * a.cannibalization
        labor = n * a.staff * a.wage * a.hours_per_day * 365 * (1 + a.benefits)
        other = n * a.upkeep + (a.marketing_early if i < 2 else a.marketing_later)
        depreciation = n * (KITCHEN_PER_WAREHOUSE + LICENSING_PER_WAREHOUSE) / YEARS
        before_tax = packs + meals - cogs - displaced - labor - other - depreciation
        flows.append(before_tax * (1 - a.tax) + depreciation)
    flows[-1] += WORKING_CAPITAL
    return flows


def npv(flows: list[float], rate: float = HURDLE) -> float:
    return sum(f / (1 + rate) ** t for t, f in enumerate(flows))


def bisect(f, low: float, high: float, tol: float = 1e-10) -> float:
    sign = f(low) > 0
    if (f(high) > 0) == sign:
        raise ValueError("No sign change in range")
    while high - low > tol:
        mid = (low + high) / 2
        low, high = (mid, high) if (f(mid) > 0) == sign else (low, mid)
    return (low + high) / 2


def irr(flows: list[float]) -> float:
    return bisect(lambda r: npv(flows, r), -0.9, 5.0)


def project_npv(a: Assumptions = BASE) -> float:
    return npv(cash_flows(a))


def break_even(field: str, low: float, high: float, a: Assumptions = BASE) -> float:
    """Value of one assumption at which NPV is zero, holding the rest fixed."""
    return bisect(lambda v: project_npv(replace(a, **{field: v})), low, high)


DRIVERS = {
    "Multipacks sold per SKU per week": ("packs_per_sku_week", 25, 50),
    "Multipack price": ("pack_price", 21.99, 26.99),
    "Annual volume growth": ("growth", 0.07, 0.17),
    "Food-court meals per day": ("meals_per_day", 25, 45),
    "Multipack cost of goods": ("pack_cogs", 0.33, 0.24),
    "Food-court meal price": ("meal_price", 7.99, 9.99),
    "Displaced sales": ("cannibalization", 0.07, 0.03),
    "Food-court cost of goods": ("meal_cogs", 0.40, 0.30),
}


def one_at_a_time() -> list[tuple[str, float, float]]:
    """NPV with each assumption at its worst and best scenario value, largest swing first."""
    rows = [(label, project_npv(replace(BASE, **{f: lo})), project_npv(replace(BASE, **{f: hi})))
            for label, (f, lo, hi) in DRIVERS.items()]
    return sorted(rows, key=lambda r: r[1] - r[2])


if __name__ == "__main__":
    m = lambda v: f"{'-' if v < 0 else '+'}${abs(v) / 1e6:,.2f}M"
    flows = cash_flows()
    print("Base cash flows:", ", ".join(m(f) for f in flows))
    print(f"NPV at 20%: {m(npv(flows))}   IRR: {irr(flows):.1%}")
    weekly_meals = replace(BASE, meals_per_day=BASE.meals_per_day * 52 / 365)
    print(f"{BASE.meals_per_day:g} meals per week instead of per day: {m(project_npv(weekly_meals))}")
    print(f"Break-even food-court meals per day: {break_even('meals_per_day', 0, 60):.1f}")
    print(f"Break-even multipacks per SKU per week: {break_even('packs_per_sku_week', 10, 60):.1f}")
    for name in ("worst", "base", "best"):
        print(f"{name:>5}: {m(project_npv(scenario(name)))}   with listed growth: {m(project_npv(scenario(name, True)))}")
    print("One assumption at a time (worst value, best value):")
    for label, lo, hi in one_at_a_time():
        print(f"  {label:<34}{m(lo):>12}{m(hi):>12}")
