# Exergy slides

![Slide 1, final state of the animation](exergy_slide1_Al2O3-paths.png)

![Slide 1, after click 14 (the four equation boxes)](exergy_slide1_Al2O3-paths_equations.png)

The previews come from LibreOffice, which draws the limitation and perspective panels from their fallback images (old text and sizes). PowerPoint shows the updated text (L3: ≈ 33 kJ/mol) at 13 pt and 15–16 pt.

`exergy_slide1_Al2O3-paths.pptx` holds the two exergy slides of the defence. Slide 1 builds up in 17 clicks. All values are in kJ per mol of Al₂O₃, from FactSage (GTOX database); only the reference-species exergies b_k come from Szargut (1989) and De Meester et al. (2006).

| Clicks | What appears |
|---|---|
| 1–6 | Technosphere / ecosphere schema: alumina at H, S, N; exchanges δQ, δW_b, δN_k; maximum work δW_max |
| 7 | Exergy levels on a broken axis in kJ mol⁻¹: Al₂O₃ at 1000 K (44.2), Al₂O₃ at T₀, p₀ (4.7), environment reference species Σν_k k^env (0) |
| 8 | Physical step, shared by both Szargut paths: −39.4 (heat δQ), with the Szargut direct equation |
| 9 | Szargut direct (De Meester): reaction to the pure reference species Σν_k k°, ΔrG° = −2.4 (Al₂O₃ + SiO₂ → sillimanite) |
| 10 | Szargut direct: Σν_k k° → Σν_k k^env, −Σν_k b_k = −2.35 |
| 11 | Szargut indirect (Szargut): Al₂O₃ at T₀, p₀ → elements, −ΔfG° = +1582, with its equation |
| 12 | Szargut indirect: standard chemical exergy of the elements, −Σn_i b_ch,i = −1587 |
| 13 | Thermochemical: Al₂O₃ at 1000 K → elements, +1543 (then the same element step), with its equation |
| 14 | Direct: Al₂O₃ at 1000 K → Σν_k k^env, −44.2, with its equation |
| 15 | Equation boxes leave; the determining step (G°_k − G_k^env of the reference species) is ringed: sillimanite 4.7 vs kaolinite 38.0 (+33) |
| 16–17 | Limitations (L2, L3) and perspective |

FactSage GTOX data (J/mol unless stated):

| Quantity | Value |
|---|---|
| Al₂O₃ 1000 K → 298.15 K | ΔH = −77 971.9, ΔS = −129.279 J/mol/K → b_ph = −(ΔH − T₀ΔS) = 39.43 kJ/mol |
| ΔfG° Al₂O₃ | −1 582 306.6 |
| ΔfG° SiO₂ (quartz) | −856 318.2 |
| ΔfG° sillimanite | −2 441 013.4 |
| ΔfG° kaolinite, per AlSiO₂.₅(OH)₂ | −1 899 820.4 |
| ΔfG° H₂O(l) / H₂O(g) | −237 190.0 / −228 606.6 |
| ΔrG° Al₂O₃ + SiO₂ → sillimanite | −2 388.7 |
| ΔrG° Al₂O₃ + 2SiO₂ + 2H₂O(l) → kaolinite | −30 317.8 |

Derived: b_ch = 2.39 + 3.79 − 1.44 = 4.74; B(1000 K) = 44.17; Σn_i b_ch,i = b_ch − ΔfG° = 1587.05 (consistent with these data, not Szargut's tabulated element exergies); b(H₂O, l) = 9.49 + (ΔfG°_l − ΔfG°_g) = 0.91; b_ch with kaolinite = 30.32 + 12.26 − 2·1.37 − 2·0.91 = 38.02.

`build_slide1.py` regenerates slide 1 from the original deck (`python build_slide1.py <unpacked deck dir>`).
