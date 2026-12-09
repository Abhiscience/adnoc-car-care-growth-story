# From 1.9% to 10%: how car care can restart ADNOC Distribution's non-fuel growth

**Live story:** https://abhiscience.github.io/adnoc-car-care-growth-story/

**PDF:** [ADNOC_Car_Care_Growth_Story_Abhinav_Sharma.pdf](ADNOC_Car_Care_Growth_Story_Abhinav_Sharma.pdf). 11-page A4 report with contents, chapter headings and key findings; every "Open the model" button and screenshot links to the live model. Rebuild with `python3 make_pdf.py`.

A capstone that ties my car-care projects into one problem-to-solution story. ADNOC Distribution's UAE non-fuel transactions slowed from +9.3% in 2025 to +1.9% in the first nine months of 2026, while its 2030 strategy needs roughly 10% a year. Each chapter answers one question and links to the working model behind it.

| Chapter | Question | Detailed work |
|---|---|---|
| 1 Demand | Where are the cars? | [GCC touchpoint map](https://abhiscience.github.io/gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html) · [repo](https://github.com/Abhiscience/gcc-car-care-touchpoint-model) |
| 2 Where and how | Where to add car care, retrofit or new-build? | [Service-gap decision check](https://abhiscience.github.io/gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html#service-gap) |
| 3 Today's bays | Can the 184 lube bays do more? | [Kaizen bay simulator](https://abhiscience.github.io/car-care-opex-toolkit/simulators/3G_Kaizen_Bay_Simulator.html) · [Scenario simulator](https://abhiscience.github.io/car-care-opex-toolkit/simulators/Car_Care_Scenario_Simulator.html) · [repo](https://github.com/Abhiscience/car-care-opex-toolkit) |
| 4 The future site | What does a future site look like? | [Car Care Hub Twin](https://abhiscience.github.io/car-care-hub-twin/Car_Care_Hub_Twin.html) · [repo](https://github.com/Abhiscience/car-care-hub-twin) |
| 5 Does it add up? | Does it reach 10%? | [Monte Carlo simulation](https://abhiscience.github.io/gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html#sim) |
| 6 Running it | How would we run it? | [Network scorecard](https://abhiscience.github.io/car-care-opex-toolkit/scorecard/car_care_scorecard.html), risk register, mystery shop |

**The answer, in order:**
1. Win back store conversion.
2. Make today's 184 lube bays faster with Kaizen (27.6 to 20 minutes a job, about AED 57m gross profit a year).
3. Retrofit before building.
4. Grow Saudi car care through partner or leased sites, not owned new-builds.
5. Hold new-builds in Egypt, and design new sites around the wash tunnel.

The full programme gives a median of +10.7% in 2027, with a 65% chance of beating 10%.

Independent outside-in work by Abhinav Sharma (MBA International Business, Curtin University Dubai), built only on public information. Not ADNOC Distribution material.

## Files
- `index.html`: the story page (self-contained, opens in any browser)
- `img/`: screenshots of each project, taken 9 December 2026
- `make_pdf.py`: renders the PDF from `index.html` (Playwright + Chrome)
