"""Expected values are the saved results in the team's original workbook."""
from dataclasses import replace

import pytest

import model as m


def test_base_case_matches_workbook():
    flows = m.cash_flows()
    assert flows[0] == pytest.approx(-142_863_482.20, abs=1)
    assert flows[1] == pytest.approx(-835_935.46, abs=1)
    assert flows[4] == pytest.approx(61_897_229.76, abs=1)
    assert m.npv(flows) == pytest.approx(32_034_559.12, abs=1)
    assert m.irr(flows) == pytest.approx(0.247941, abs=1e-6)


@pytest.mark.parametrize("name, value", [("worst", -316_570_343.66), ("base", 32_034_559.12), ("best", 439_778_472.22)])
def test_scenario_table_with_listed_growth_matches_workbook(name, value):
    assert m.project_npv(m.scenario(name, listed_growth=True)) == pytest.approx(value, abs=1)


@pytest.mark.parametrize("name, millions", [("worst", -273.94), ("best", 320.53)])
def test_selector_holds_growth_constant(name, millions):
    assert m.scenario(name).growth == m.BASE.growth
    assert m.project_npv(m.scenario(name)) / 1e6 == pytest.approx(millions, abs=0.01)


def test_weekly_reading_of_food_court_volume_reverses_the_decision():
    weekly = replace(m.BASE, meals_per_day=35 * 52 / 365)
    assert m.project_npv(weekly) / 1e6 == pytest.approx(-71.58, abs=0.01)


def test_break_even_points_have_zero_npv():
    for field, lo, hi, expected in [("packs_per_sku_week", 10, 60, 37.37), ("meals_per_day", 0, 60, 25.72)]:
        v = m.break_even(field, lo, hi)
        assert v == pytest.approx(expected, abs=0.01)
        assert m.project_npv(replace(m.BASE, **{field: v})) == pytest.approx(0, abs=1)


def test_multipack_volume_is_the_largest_driver():
    assert m.one_at_a_time()[0][0] == "Multipacks sold per SKU per week"
