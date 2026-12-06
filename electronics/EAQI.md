# AirBox cost per subsystem

Unit prices at the 10+ price bracket, looked up with KINA (LCSC / TME / Mouser) on 2026-11-02.


| Subsystem | Source / MPN | Cost (USD) | Notes |
|---|---|---|---|
| **Battery – Li-ion, 1S** (min. 1 cell) | TME `ACCU-INR18650-HJ2` (LG INR18650-HJ2, 3.0 Ah × 3.6 V = 10.8 Wh), €6.12 | **$0.65 / Wh**; minimum pack **10.8 Wh = $7.04** | **Cannot be charged below 0 °C.** No balancer needed. |
| Battery – Na-ion, 2S (low-temp option, min. 2 cells) | Jauch NaCR-18650 (1.2 Ah × 3.0 V = 3.6 Wh per cell). Stocked sparingly in chinese stores. | **≈ $1.4–3.3 / Wh**; minimum pack **7.2 Wh ≈ $10–24** (+ $0.59 balancer) | Typically chargeable down to about −20 °C. |
| Battery – LTO, 2S (low-temp option, min. 2 cells) | Ecolto Energy HC18650 (1.5 Ah × 2.4 V = 3.6 Wh per cell), DigiKey €3.41 | **≈ $1.09 / Wh**; minimum pack **7.2 Wh = $7.84** (+ $0.59 balancer) | Typically chargeable down to about −30 °C, with very long cycle life. |
| **Solar panel** | Voltaic Systems P126 (6 V, 2 W ETFE), DigiKey | **$19.05** |  |
| **Charger** | BQ25798RQMR (LCSC C2876593) $2.41, APS0420M1R0A $0.13, 4× AO3400A $0.36, USB-C USB4125-GF-A $0.85, passives/connectors ≈ $0.39 | **$4.13** | Solar + USB-C charging. |
| **Balancer** | ETA3000D2I (LCSC C7465544) $0.38, APS0420M1R0A $0.13, passives/conn ≈ $0.08 | **$0.59** | Required for 2S packs (Na-ion, LTO). |
| **Power converter** | TPS630701RNMR (LCSC C2876599) $1.69, APS0420M1R5A + APS0420M1R0A $0.26, 15× 10u + misc $0.26 | **$2.21** |  |
| **nRF9151 + passives + Kyocera LTE antenna** | nRF9151-LACA-R7 (Mouser) $19.14, KYOCERA AVX P822601 (LCSC C5348184) $1.99, TPD3F303DPVR $0.99, Nano-SIM SIM8075 (TME) $0.58, matching + decoupling + ferrite ≈ $0.49, U.FL $0.12 | **$23.31** |  |
| **GPS antenna** (for nRF9151) | Commercial GNSS antenna with onboard LNA | **$12.00** → **$4.00** with self-made QHA | |
| Alternative core: **nRF7002 DK equivalent** | nRF5340-QKAA-R7 (LCSC C3606967) $8.02, nRF7002-QFAA-R7 (TME) $3.58, 32 MHz + 40 MHz + 32.768 kHz crystals $0.42, Wi-Fi dual-band chip antenna WLA.10 (Mouser) $0.95, ≈ 40 passives ≈ $0.60 (est.) | **$13.56** | Wi-Fi 6 + BLE, **no LTE and no GNSS**. |
| **Sensor – PM / T / RH / VOC / NOx / CO2** | Sensirion SEN66-SIN-T (Mouser) $54.92, Sensirion SEN5x jumper cable (GHR-06V → 2.54 mm, Mouser 403-SEN5XJUMPERCABLE) $6.03. | **$61.06** | |
| **Sensor – PM / T / RH / CO2** (outdoor) | Sensirion SEN63C-SIN-T (LCSC C52088895) $26.40, same SEN5x jumper cable $6.03 | **$32.54** | No VOC / NOx (not used by eAQI). |
| **NO2 sensor** | SPEC Sensors 968-047 (DigiKey)  | **$50.00** → **$30.00** with reverse engineering | 0–20 ppm, ±2 %, 0.1 ppm resolution. |
| **O3 sensor** | SPEC Sensors 968-046 (DigiKey) | **$50.00** → **$30.00** | Same specs as NO2. |
| **SO2 sensor** | SPEC Sensors 968-006 (DigiKey) | **$50.00** → **$30.00** | Same specs as NO2. |
| **E-ink screen** | [Waveshare 3.97inch e-Paper HAT+ (G)](https://www.waveshare.com/product/displays/e-paper/epaper-2/3.97inch-e-paper-hat-plus-g.htm) | **$20.00** | Indoor builds only. |
| Misc parts, enclosure  | | **$12** | Board, passives |

## Builds

Totals are the sum of the subsystem rows above. "Reduced" uses the self-made QHA GPS antenna ($4) and reverse-engineered SPEC sensors ($30 each).
LTE data plan / SIM subscription is not included.

| Build | Use case | Subsystems | Total | Reduced |
|---|---|---|---|---|
| **Indoor – Wi-Fi** | Homes, offices with Wi-Fi | Li-ion 1S ($7.04), charger ($4.13, USB-C only), power converter ($2.21), nRF7002 core ($13.56), SEN66 ($61.06), e-ink ($20.00), misc ($12.00) | **$120.00** | — |
| **Indoor – Wi-Fi, no battery** (poor man's) | Permanently plugged in, cheapest product | USB-C power only, no charger ($0.86), power converter ($2.21), nRF7002 core ($13.56), SEN66 ($61.06), misc ($12.00) | **$89.69** | — |
| **Indoor – LTE** | Schools and other sites without usable networks | Li-ion 1S ($7.04), charger ($4.13), power converter ($2.21), nRF9151 ($23.31), GPS antenna ($12.00), SEN66 ($61.06), e-ink ($20.00), misc ($12.00) | **$141.75** | **$133.75** |
| **Outdoor – SEN63C** | Outdoor PM / CO2; **not fully eAQI compliant** (no NO2, O3, SO2) | LTO 2S ($7.84) + balancer ($0.59), solar ($19.05), charger ($4.13), power converter ($2.21), nRF9151 ($23.31), GPS antenna ($12.00), SEN63C ($32.54), misc ($12.00) | **$113.67** | **$105.67** |
| **Outdoor – SEN63C, winter shutdown** | Same as above, with a **Li-ion** battery instead of LTO. The device **shuts down whenever the temperature is below 0 °C** and resumes above it; data for those winter periods is interpolated | Li-ion 1S, 1× HJ2, 10.8 Wh ($7.04; 1.5× the LTO pack's energy), no balancer, solar ($19.05), charger ($4.13), power converter ($2.21), nRF9151 ($23.31), GPS antenna ($12.00), SEN63C ($32.54), misc ($12.00) | **$112.28** | **$104.28** |
| **Outdoor – eAQI traffic** | Roadside stations | Outdoor – SEN63C + NO2 sensor ($50.00) | **$163.67** | **$135.67** |
| **Outdoor – eAQI industrial / background** | Industrial and background stations; traffic capable with good placement | Outdoor – SEN63C + NO2 ($50.00) + O3 ($50.00) | **$213.67** | **$165.67** |

Outdoor builds with SPEC sensors must keep them powered all the time (60 min stabilization, 30–45 µW).
