# Decision log

The judgment calls behind this analysis: what was chosen, what was considered instead, and why. Useful if you adapt the method to a different question.

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Base year | 2011 | 2007, 2010 | 2011 is when the first baby boomers turned 65, so it marks the start of the retirement wave. Earlier research (Bank of Canada, Statistics Canada) already covers the drag from 2007. |
| Decomposition weights | Midpoint (Shapley) | Base-year weights; end-year weights | Base- or end-year weights leave an interaction term (about +0.16 points over 2011–26) that has to be assigned somewhere. Midpoint weights split it evenly and the parts add up exactly. Base-year gives aging −4.11 / rate +2.14; end-year −3.95 / +2.30; midpoint in between. |
| One long span or annual chaining | Chained annually | A single 2011 → 2026 comparison | Chaining shows when the offset happened and lets any sub-period be summed. A single span mixed seasonally different months in the final year. |
| Age groups | 5-year groups, 70+ at the top | 10-year groups; 65+ at the top | Participation falls steeply between 55 and 70, so wide groups hide part of the aging. Splitting 65–69 from 70+ keeps the drop between them in the aging effect. |
| Split by sex | Yes, for the breakdown by sex (24 cells) | Age only | The offset came mostly from women, which is a central finding. The headline totals (−4.11 and +2.20) use the age-only split (12 cells); the age-by-sex split gives −4.07 for aging, a small difference from shifts in the sex mix within age groups. |
| Latest year | Same months year to date | Wait for full-year data; use the last 12 months | The analysis asks what's happening now. Same months avoid seasonal bias in unadjusted data. The cost is a noisier final step, flagged in the article. |
| Data | Unadjusted monthly LFS | Seasonally adjusted series | Detailed age-by-sex series aren't published seasonally adjusted. Annual averages remove seasonality anyway. |

## Provincial follow-up

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Shares of Canada's offset | One national decomposition with 120 province × age groups | Weight each province's own offset by its population share | The 120-group version adds up exactly to the national total, so "Quebec supplied 49%" is a clean statement. Weighting separate runs doesn't add up, because each province's rate has its own denominator. Cost: Canada's offset is 2.17 rather than 2.20 (shifts in where people live count as population mix). |
| Older-worker comparison | Age-standardized 55–69 rate, Canada's 2011 weights | Plain 55–69 or 55+ rates | Plain rates fall as a province's older population shifts toward the late 60s. Early on, plain rates made all three Prairie provinces look like they were falling; standardized, Saskatchewan and Manitoba are flat and only Alberta falls. |
| Source for older-worker rates | Published annual table 14-10-0327-01 | Rates computed from the monthly table | Anyone can look the published rates up. Small-province rates computed from rounded monthly cells can differ by up to 1.5 points (Prince Edward Island). |
| Periods | 2011–19, 2020–23, since 2024, as averages per year | 2011–19 against since 2024 only | Dropping 2020–23 hid 39% of the offset and understated Ontario, whose biggest gains came in 2020–23. Averages per year let periods of different lengths sit on one chart. |
| Chart 3 groups | Quebec, Ontario, BC, Atlantic, Prairies | All ten provinces | The seven smaller provinces together supply about 5% of the offset; ten rows of near-zero bars would bury the story. Every province is in the tables. |
| Suppressed values | Fill as total minus the other sex | Drop the province; start later | The fill is exact arithmetic (men + women = total), affects only the split by sex, and keeps every province in from 2011. Every fill is listed. |
| Rounding check | Parts must match the actual change within 0.1 points | 0.02, as for Canada | Rounding to the nearest 100 people leaves gaps up to 0.08 in Prince Edward Island. A coding error would be much bigger. |
| Room left | Two benchmarks: best provinces (0.5–0.9 pt) and remaining gaps (about 0.1 pt) | A single "ceiling" | The best rates come mostly from the Prairies and PEI and may not carry over, so they're a benchmark, not a ceiling. The remaining-gaps figure answers a narrower question: what if the four provinces that started below Canada in 2011 caught up where they're still behind? |
| Why Chart 1's bars line up | Recompute each aging drag with Canada's rates; partial correlation on the 2011 older-worker rate | Read the pattern as aging pulling older people into work | The drag barely changes with Canada's rates, so it reflects how fast each province aged. Once the 2011 starting point is accounted for, the link between the bars is about zero. With ten provinces the ranges are wide, so this is evidence, not proof. |
| Word for the participation effect | "Offset", defined once as arithmetic | "Participation effect"; "within-age-group rise" | Shorter in posts, and Chart 1 shows it offsetting aging in most provinces. Defined as arithmetic so it isn't read as aging causing it. |

## Title history

The article's title changed three times while the analysis was being written up. Each change moved the title closer to the main finding: what is happening now that population growth has slowed.

| # | Date | Title | Why it changed |
|---|---|---|---|
| 1 | Nov 16, 2026 | Nothing pushing back: the full weight of aging returns to Canada's labour market | Working title for the first draft. |
| 2 | Nov 23, 2026 | Aging's full drag returns | Shorter title for the Substack draft. |
| 3 | Nov 24, 2026 | **Canada's aging drag is back, and nothing is offsetting it** (final) | Titles 1 and 2 covered aging's return but not the other half of the finding: rising participation no longer offsets it. Considered and rejected: "Canada's aging drag is back at full strength" (only half the story; −0.36 is about its normal pace), "As population growth slows, aging's full drag returns", "With fewer newcomers, aging is back at full strength", and "Canada's participation rate has lost its cushion". |

Final subtitle: *So far in 2026, with population growth slowing, the participation rate is falling at roughly aging's pace.*
