# Exergy slides

![Slide 1, final state of the animation](exergy_slide1_Al2O3-paths.png)

`exergy_slide1_Al2O3-paths.pptx` holds the two exergy slides of the defence. Slide 1 builds up in 16 clicks:

| Clicks | What appears |
|---|---|
| 1–6 | Technosphere / ecosphere schema: alumina at H, S, N; exchanges δQ, δW_b, δN_k; maximum work δW_max |
| 7 | Exergy levels: Al₂O₃ at 1273 K (69.8), Al₂O₃ at T₀ (4.8), dead state (0) |
| 8 | Path 1, physical exergy: R → J, −65.0 (heat δQ) |
| 9–11 | Path 1, chemical exergy, exchanging matter δN_k: SiO₂ taken from env. (+1.4), reaction (−2.5), Al₂SiO₅ released (−3.8). B = 65.0 + 4.8 = 69.8 |
| 12 | Path 2, thermochemical exergy: R → elements at T₀, +1517 |
| 13 | Standard reference exergy of the elements, −1587; same total −69.8 |
| 14 | Same data, other reference species: sillimanite 4.8 vs kaolinite 38.2 kJ/mol |
| 15–16 | Limitations (L2, L3) and perspective |

Numbers come from `5_Didactic_Al2O3-chemical-exergy-paths.ipynb` (USGS data, Szargut and De Meester reference-species exergies).
`build_slide1.py` regenerates slide 1 from the original deck (`python build_slide1.py <unpacked deck dir>`).
