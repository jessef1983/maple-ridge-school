# Sap House Extension - Load Check (screening, for the engineer)

Allowable stress design. Snow and wind per ASCE 7-16 as carried in the 2020 BCNYS; see the
note on the 2025 code at the end. Every input marked CONFIRM must be verified before the
set is stamped.

## Inputs
- Ground snow pg = **40 psf** (2020 NYS map; City of Kingston Table R301.2(1), next town north). CONFIRM for Esopus.
- Ce = 1.0, Ct = 1.2 (open, unheated), Is = 1.0 (Risk Category II, conservative; an agricultural building could be RC I).
- Roof: 3:12 (14.0 deg), asphalt shingle on 2x6 T&G. Dead load 12 psf.
- Wind 115 mph (ultimate), Exposure C assumed. Frost depth **48"**. Soil 1500 psf presumptive.
- Lumber SPF No.2 (Fb 875, Fv 135, E 1.4M psi), CD = 1.15 for snow.

## Snow loads
- Flat roof snow pf = 0.7 x Ce x Ct x Is x pg = **33.6 psf**
- Slope < 15 deg, so the minimum pm = 20 psf applies; it does not govern.
- Sloped roof snow ps = Cs x pf = **33.6 psf** (Cs = 1.0).
- Snow density = 19.2 pcf; balanced depth hb = 1.75 ft.

### Drift on the north room roof against the north gable wall
- The step is zero at the wall lines (the eaves line up) and greatest at the porch ridge, where the main
  roof is 3.2 ft above the porch roof. Clear height above balanced snow there: hc = 1.48 ft.
- Leeward drift (upwind main roof lu = 32.1 ft): hd = 2.13 ft. Windward (porch lu = 17.0 ft): 0.75 x ... = 1.08 ft.
- Design drift hd = **1.48 ft** (capped at hc), width w = 4hd = 5.9 ft, peak surcharge **28 psf** at
  the wall, tapering to zero. It sits on the first three or four porch rafters, centered on the ridge,
  and only near the ridge (it dies out toward the break beams). Depth of the room doesn't change it.

### Sliding snow onto the east awning
- Main roof eave-to-ridge W = 7.4 ft, cedar shakes (non-slippery) at 8.6:12, so sliding applies.
- 0.4 x pf x W = 99 plf, spread over the awning's 9.1 ft (reduced from 15 ft): **+6.6 psf**.
- Snow guards on the main roof above the awning would control impact; recommended either way.

## Members (ASD, snow governs)
Roof design load D + S = 12 + 33.6 = **45.6 psf** (horizontal projection), simple spans (conservative).

| Member | Span | w (plf) | fb / F'b (psi) | fv / F'v (psi) | Snow defl. / L/240 | Ratio | | Note |
|---|---|---|---|---|---|---|---|---|
| North room rafter, outer span (2x10 @ 24") | 6.0' | 91 | 230 / 1273 | 30 / 155 | 0.01" / 0.30" | 0.19 | OK |  |
| North room rafter, purlin to ridge, in drift (2x10) | 6.6' | 148 | 458 / 1273 | 53 / 155 | 0.04" / 0.33" | 0.36 | OK | ridge held by rafter ties |
| North room purlin / break beam (dbl 2x12) | 7.8' | 484 | 693 / 1006 | 84 / 155 | 0.06" / 0.39" | 0.69 | OK | trib 10.6 ft |
| North room eave beam (dbl 2x10) | 7.8' | 256 | 542 / 1107 | 54 / 155 | 0.06" / 0.39" | 0.49 | OK | trib 5.6 ft |
| East purlin, (2) 1-3/4x11-7/8 LVL, no M3 | 15.8' | 484 | 2194 / 2994 | 138 / 328 | 0.51" / 0.79" | 0.73 | OK | trib 10.6 ft |
| Awning rafter (2x10 @ 24", sistered) | 6.9' | 104 | 344 / 1273 | 39 / 155 | 0.03" / 0.34" | 0.27 | OK |  |
| Awning eave beam (dbl 2x10) | 7.3' | 300 | 561 / 1107 | 59 / 155 | 0.05" / 0.37" | 0.51 | OK | trib 5.7 ft |

- **Rafter ties (north room):** thrust in a rafter pair spanning purlin to purlin with drift = **1967 lb**. A 2x6 tie
  in the lower third works in tension, but the end connections are the weak link: a 1/2" bolt through two
  1-1/2" SPF members is good for about 500 lb (single shear, snow), so each end needs **4 bolts**, or use
  a pair of 2x6 ties sandwiching the rafters (double shear, half as many bolts). Engineer to size.
- **Existing 7-1/2" x 8" long beam** (east side, takes the awning rafter heels), worst bay 137" clear:
  bending stress about 473 psi today, about **911 psi** with the awning. Species and grade
  are unknown (rough-sawn). That is fine for No.1 oak or Douglas fir and marginal for hemlock or
  pine. **Engineer to check, or add a post under the long beam at mid-bay inside the building.**

## Posts and footings
| Post | Roof load (lb) | Bearing area (sf) | Soil pressure (psf, incl. footing) | vs 1500 | Note |
|---|---|---|---|---|---|
| M2 (west purlin, middle row) | 3,760 | 6.25 | 1,013 | OK | F3 concrete pier, 30x30 footing |
| N3 / N7 (LVL ends) | 4,299 | 6.25 | 1,100 | OK | F3; N7 upgraded from a 12in tube |
| N7 if left on a 12in tube | 3,815 | 2.64 | 1,699 | OVER | too small - use F3 |
| N2 (west purlin, front row) | 2,364 | 6.25 | 790 | OK | incl. 12" gable overhang |
| N6 (west purlin, back row) | 1,993 | 2.64 | 1,009 | OK | 12" tube, 22" base; drift |
| M1 / M4 (eave beam, middle) | 1,989 | 6.25 | 730 | OK |  |
| A2 / A3 (awning) | 2,190 | 2.64 | 1,083 | OK | 12" tube, 22" base |
| A4 (awning + north room eave) | 2,089 | 2.64 | 1,045 | OK | 12" tube, 22" base |

- 6x6 posts (SPF No.2, about 8' unbraced) carry roughly 9,000 lb in compression; the largest post load
  here is about 4,299 lb (N3/N7, LVL ends). OK.
- **Frost depth:** Kingston's table lists **48"**. The plan and the engineer's 11/4 note say holes about
  3' (36") deep. If Esopus also uses 48", every footing bottom (tubes and pier footings) must be at
  least 48" below grade. **Confirm with the Esopus building department before pouring A1-A4.**
  At 48" each tube footing needs about 0.8 cu ft more concrete (about 2 more 60 lb bags each).

## Wind (north room enclosed, woodshed open)
- qh = 0.00256 Kz Kzt Kd Ke V^2 = 24.5 psf (Kz 0.85, Kd 0.85, h < 15 ft, Exposure C).
- The room has ordinary doors now, but the woodshed beside it is open, so the roof is still checked as **partially enclosed**
  (GCpi = +/-0.55). Roof uplift 19.3 psf ASD, net of 0.6D = **12.1 psf**.
- Net uplift at a middle-row post about 998 lb; the pier and footing (2,573 lb) resist it
  only if the post base is anchored into the pier with a rated uplift base (ABU66Z, not a plain ABA).
- Hurricane ties (H2.5A or equal) at every rafter at every bearing.
- Walls: about 18 psf ASD on the windward wall; 2x6 studs at 16" o.c., 8' tall, carry that easily.
- **Lateral system:** the room's 2x6 stud walls, sheathed outside with 1/2" plywood (blocked, nailed as
  shear walls), brace the roof. Full-height sheathed lengths after openings: west about 10' (3' door +
  3' window), east about 10' (two windows), north about 13'-6" (two windows). The open woodshed bay
  (N1/M1/N5) is braced back to the room's west wall through the roof deck and purlin; add knee braces
  at N1, M1 and N5 if the engineer wants them.
  Rough wind shear along the 16' length about 1,810 lb vs about 200 plf x 10' = 2,000 lb.
  **Engineer to confirm sheathing nailing, and hold-downs at the barn-door posts.**

## Heated room (wood stove)
- Snow: kept Ct = 1.2 (unheated) for the whole roof. Heating lowers Ct and the snow load, so this is conservative;
  R-49 foam keeps the roof surface cold anyway.
- Slab: frost-protected shallow foundation per ASCE 32, designed as an UNHEATED building (the stove is occasional),
  so XPS goes under the whole slab plus wings at the edges and corners. The room posts stay on their own 48"
  footings with isolation joints at the slab; the stud walls carry no roof load. Engineer to size the XPS.

## Code note (2025 Uniform Code)
Permit applications filed on or after 2025-12-31 fall under the 2025 BCNYS, which uses ASCE 7-22
reliability-targeted (strength-level) ground snow loads, with the 2020 NYS map kept as a floor and
the importance factors re-added (RC I 0.8, III 1.1, IV 1.2). An ASCE 7-22 strength-level pg of about
1.6 x 40 = 64 psf, used with the 0.7S ASD factor, works out to about the same design snow as above
(within about 10%), and every member above has at least that much reserve except the existing long
beam. The engineer should pull the site value from the ASCE Hazard Tool at the site coordinates.
