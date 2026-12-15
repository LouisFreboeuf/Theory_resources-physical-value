# Exergy slides

![Slide 1, final state of the animation](exergy_slide1_Al2O3-paths.png)

![Slide 1, after click 13 (the three equation boxes)](exergy_slide1_Al2O3-paths_equations.png)

`exergy_slide1_Al2O3-paths.pptx` holds the two exergy slides of the defence. Slide 1 builds up in 16 clicks. All values are in kJ per mol of Al₂O₃.

| Clicks | What appears |
|---|---|
| 1–6 | Technosphere / ecosphere schema: alumina at H, S, N; exchanges δQ, δW_b, δN_k; maximum work δW_max |
| 7 | Exergy levels: Al₂O₃ at 1000 K (48.6), Al₂O₃ at T₀, p₀ (9.1), environment reference species Σν_k k^env (0) |
| 8 | Szargut path, physical step R → J: −39.4 (heat δQ), with the Szargut equation box |
| 9 | Szargut path, reaction to the pure standard reference species Σν_k k°: ΔrG° = −6.8 (Al₂O₃ + SiO₂ → Al₂SiO₅) |
| 10 | Szargut path, Σν_k k° → Σν_k k^env: −Σν_k b_k = −2.35 |
| 11 | Thermochemical path R → elements at T₀: +1543, with its equation box |
| 12 | Standard reference exergy of the elements: −Σn_i b_ch,i = −1591 |
| 13 | Direct path R → Σν_k k^env: −48.6, with its equation box |
| 14 | Equation boxes leave; the determining step (G°_k − G_k^env of the reference species) is ringed, with sillimanite 9.1 vs kaolinite 37.9 |
| 15–16 | Limitations (L2, L3) and perspective |

Data: FactSage (FactPS) values supplied by the author:

| Step | ΔG | ΔH | ΔS (J/mol/K) |
|---|---|---|---|
| Al₂O₃ 1000 K → 298.15 K | 87.06 | −77.97 | −129.279 |
| Al₂O₃ → 2Al + 1.5O₂ (standard) | 1582.31 | 1675.69 | 313.216 |
| Al₂O₃ + SiO₂ → Al₂SiO₅ | −6.80 | −9.81 | −10.100 |
| Al₂O₃ + 2SiO₂ + 2H₂O → Al₂Si₂O₅(OH)₄ | −30.32 | −50.81 | −68.744 |

Physical exergy is b_ph = −[ΔH − T₀ΔS] of the cooling step = 39.43 (not the ΔG of 87.06, which is taken at varying T). Reference-species exergies b_k are Szargut's (b(Al₂SiO₅) = 3.79, b(SiO₂) = 1.44).

`build_slide1.py` regenerates slide 1 from the original deck (`python build_slide1.py <unpacked deck dir>`).
