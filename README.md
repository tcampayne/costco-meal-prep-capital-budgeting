# Costco meal-prep launch: capital budgeting model

Should Costco launch a prepared-meals line? This is a Python rebuild of the financial model from a UCF team strategy project, with tests that reproduce the original workbook to the dollar.

**Academic project.** Not affiliated with or endorsed by Costco. Every figure is a case assumption or projection, not company data.

[Case study](https://tcampayne.github.io/projects/costco-meal-prep/)

## The answer

The base case clears the 20% hurdle: **+$32.03M projected NPV** and a **24.8% IRR** on a $142.9M commitment. The margin for error is thin.

| Assumption | Base case | Break-even | Room before the plan fails |
| --- | ---: | ---: | ---: |
| Multipacks sold per SKU, per warehouse, per week | 40 | 37.4 | 7% |
| Food-court meals sold per warehouse, per day | 35 | 25.7 | 27% |

Each break-even holds every other assumption fixed. So before a national rollout, I would pilot a few warehouses and measure multipack sell-through first, then food-court volume.

![NPV when each assumption moves between its worst and best scenario value](charts/drivers.png)

![Projected base-case cash flow by year](charts/cash_flows.png)

## Two problems the rebuild surfaced

1. **Units.** The workbook models 35 food-court meals per warehouse per *day*. The team's presentation said per *week*. Read as weekly, the project falls to **−$71.58M**.
2. **Scenario growth.** The scenario tab lists 7%, 12.5% and 17% volume growth, but the workbook's selector uses 12.5% in every case.

| Scenario | NPV as the selector runs it | NPV with the listed growth |
| --- | ---: | ---: |
| Worst | −$273.94M | −$316.57M |
| Base | +$32.03M | +$32.03M |
| Best | +$320.53M | +$439.78M |

## Run it

```bash
pip install -r requirements.txt
python model.py          # results, break-evens and drivers
python -m pytest         # checks against the workbook's saved values
python make_charts.py
```

`model.py` uses only the standard library.

## What the model covers

- Rollout from 350 to 643 warehouses by year 4, over seven years of cash flows.
- $24.99 frozen five-packs and $8.99 food-court meals, with separate volumes and cost of goods.
- Kitchen labor, upkeep, marketing, displaced sales, 35% tax, straight-line depreciation and recovered working capital.

**Limitations.** Kitchens for all 643 warehouses are charged up front, which understates NPV if spending is phased. Losses are assumed to offset tax elsewhere in the company. Only the inputs in the scenario tab are varied. There is no demand data behind the volumes, which is why the pilot comes first.

## Credit

The original concept, report and workbook were a UCF team project. I worked across competitive analysis, pricing, rollout planning and financial scenarios. This Python version, its tests and the sensitivity analysis came afterward and were built with AI coding assistance (Claude Code). The original workbook, report and slides are not included.

Code is MIT licensed.
