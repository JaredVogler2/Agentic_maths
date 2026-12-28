# Battery terminal value

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Original lead SC-03](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57) · [Reproduce](REPRODUCE.md)

**Energy systems** · Computational follow-up · 28 December 2026

## Research question

Does a forecast adjustment still lose value when policies end with equal stored energy? [SC-03](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57-L71) concerns battery decisions in ERCOT. [End-of-horizon effects](https://scispace.com/papers/terminal-energy-valuation-and-end-of-horizon-effects-in-igjl6zy93upw?utm_source=chatgpt&utm_medium=tool) are established. The open comparison is the impact on the particular replication panels in this [benchmark](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/tree/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit).

**Current result.** With future energy prices between zero and twice each panel's closing price, the W7 adjustment loses at least $74.12 across three panels if each of five ancillary prices is capped at 23% of that closing price. At 25% there is a [common-target continuation](RESERVES.md) giving a gain of at least $80.31. These are conditional comparisons with the archived weekly decisions fixed.

## Next test

Check the last energy price used for W7's June 1–7 UTC panel against the $38.318292261/MWh threshold at a 24% reserve cap. Recover the archived inputs and solve the weeks with a shared terminal constraint inside dispatch. Compare with a continuous multiweek run.

## Progress log

### 2026-12-28 UTC · Sharp continuation bounds with five reserve products

The [new proof](RESERVES.md) gives attainable extremes for every horizon of at least 55 five-minute intervals. With a 24% reserve cap, one closing price determines whether a reversal is possible. The threshold follows from the value of Non-Spin capacity while the lower store catches up. The argument works for both the benchmark's continuous variables and a model allowing only one energy direction in each interval.

Two earlier ambiguous cases now have explicit witnesses. With no reserves and a negative price floor of −0.25 times each closing price, the W7 correction can gain at least $6.68. The older W5R run can gain $2,054.76 to the nearest cent even with nonnegative prices. These paths are hypothetical. Neither result establishes a gain in the original simulation.

The [exact calculation](results/reserve_envelope.txt) uses a [small extract](results/reserve_inputs.csv) checked against the pinned summaries. Separate [LP and mixed-integer tests](results/reserve_checks.txt) reproduced the bounds. The one-slot test shows simultaneous charging and discharging can help the LP at negative prices under terminal equality. See [offline replay](REPRODUCE.md).

### 2026-12-28 · Variable continuation prices and a common terminal charge

Hold each archived dispatch fixed. Let both policies choose their best subsequent energy trades under the **same price path and common feasible terminal inventory** within each panel. The [proof](VARIABLE_PRICES.md) bounds their difference for any finite number of periods, even with price reversals. At 88% charging efficiency and no ancillary services in the continuation, the W7 corrected policy loses at least $2,662.36 to the nearest cent in aggregate across three panels if each price stays within [0, 2] times its panel’s last price. Permitting prices down to −0.10 times that price still bounds the loss below by $1,449.16. A lower floor of −0.25 leaves the sign unresolved. The W5R calculation also leaves the sign unresolved at [0, 2].

The [exact calculation](scripts/variable_prices.py) tests the slope inequality on 21,222 pairs of values from a separate finite dynamic program. [Saved output](results/variable_prices.txt). The result does not cover reoptimization of the archived weeks, bidding constraints, forecast errors or future ancillary services. The pinned checkout provides audit summaries. The raw input retrieval for a fresh dispatch run did not succeed.

Use the directory `d` from [reproduction](REPRODUCE.md).

```bash
python3 -B scripts/variable_prices.py "$d/ercot-rtcb-bench" | diff -u results/variable_prices.txt -
```

### Equal ending charge after a five-hour extension · 2026-12-27

**The W7 adjustment still loses at least $2,662.36 across three replication weeks** in this sensitivity test, to the nearest cent. Keep each archived week fixed, then give both policies another five hours to reach the same stored energy. Choose any shared target from 0 to 400 MWh and a flat price from zero to twice that week's final price. Targets and prices may differ across weeks. This is a hypothetical stress range, with no ancillary services or extra costs during the extension.

| Archived run | All panels end empty at final price | All end full at final price | Range over all allowed choices |
|---|---:|---:|---:|
| [W7](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit/w7_fern.json) | −$13,660.34 | −$15,081.70 | −$27,501.03 to −$2,662.36 |
| [W5-R](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit/w5r_run.json) | −$9,080.72 | −$10,315.69 | −$22,686.15 to +$2,054.76 |

Each entry sums adjusted minus baseline revenue across the primary scarcity, calm and confirmatory scarcity panels. The original evaluation week is excluded. The [data and fitted parameters changed](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0018-fern-sensitivity-corrections.md) between runs. The W7 aggregate stays negative even though the positive confirmatory panel alone can turn negative when both batteries end full and the extension price exceeds 1.83546 times the final price.

#### How the bound works

The [benchmark battery](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/src/ercot_rtcb_bench/methods/battery.py) can move 100 MW and hold 400 MWh. Its [settlement rule](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/src/ercot_rtcb_bench/methods/rolling_lp.py#L109-L138) assigns 88% efficiency to charging and 100% to discharging. Thus five hours suffice even to charge from empty. The archive values ending energy `E` at the final price `P`, common to both policies. Positive liquidation values imply positive prices here.

Replace that liquidation payment with the best energy-only continuation to target `T` at price `kP`. For `E ≥ T` sell `E − T` MWh. Otherwise buy `(T − E) / 0.88` MWh. Cycling cannot improve revenue at a flat nonnegative price because it loses energy. The continuation value as a function of `E` therefore has two slopes, `kP` and `kP / 0.88`. Its paired difference is the archived liquidation difference multiplied by a number between `k` and `k / 0.88`. Both endpoints are attainable by choosing empty or full. The [script](scripts/terminal_extension.py) combines these endpoints with energy and ancillary revenue and enumerates all eight combinations across three panels. [Results by panel](results/terminal_extension.txt)

The extension tests the effect of settling the final inventory. Actual later prices and changes to dispatch inside each week remain untested. Next, solve the weeks again with a common terminal constraint inside the optimization, then compare against continuous multiweek dispatch.

Run from this folder after the [pinned checkout](REPRODUCE.md), with `d` set as in those instructions.

```bash
python3 scripts/terminal_extension.py "$d/ercot-rtcb-bench" > "$d/extension.txt"
diff -u results/terminal_extension.txt "$d/extension.txt"
```

### 2026-12-27 · Initial pilot

For the three W7 replication panels, the adjusted policy minus baseline totals **−$13,660.34**, including **−$10,423.32** from the assigned end value and −$3,237.01 from energy and ancillary services. One panel had a positive total. The earlier W5-R archive uses a different data vintage and fit. [Version correction](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0018-fern-sensitivity-corrections.md) · [Panel reconciliation](results/battery_results.txt)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [check_battery.py](scripts/check_battery.py)
- Saved outputs — [battery_results.txt](results/battery_results.txt)
