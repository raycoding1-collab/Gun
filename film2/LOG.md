# Test log
Every attempt, pass or fail.

## People
- Motion capture test, 5 clips, 30 poses: planted feet slide 0.10 cm at most after correction (4.6 cm before). Limit is 2 cm.
- FAIL A8.2: shoulders hunched and square (collarbones mapped to a T-pose). Mapping changed, retest due.
- FAIL A8.2: Ilo was a scaled-down adult. Dropped; rebuilt with child proportions, always fully clothed.
- Gait loops: walk and run repeat with no jump; two characters hold hands with IK.
- FAIL A8.2 (look test A): trousers show through coats, sleeves fused to torso, no hair, hood is a ball, boots look like feet. FAIL A7.1: light flat, no sun. All being rebuilt for look test B.

## Rough cut 1 (3 frames per shot, 51 frames)
- Works: rise with both figures in front of the skull; districts going dark; wings opening over the street.
- FAIL A1.5 rise: people leave frame. FAIL A2.3 shadow: it had already passed. FAIL A5.1 city: no city. Eye shot aimed at the mouth. Ascent starts under the pier. FAIL A2.7 / B2.2: shots 12 to 16 black, camera inside dust. End: face out of frame.
- Look test B: hair, hood folds, boots, low sun and long shadows now read as real. FAIL A8.2: right sleeve caught in jacket, trousers still show through Ilo's coat in one patch. Cloth now runs in two passes with a measured show-through check.

## Sound, first pass
- Built from 82 real recordings (Mixkit licence allows film use; files never go in the repo).
- A4.2 measured: silence -71.8 dB, first volley -13.8 dB, 58 dB apart (needs 20). A10.7 peak -1.57 dB. Still to be judged by ear (C10).

## Rough cut 2 and look test C
- Rough cut 2: all 17 shots readable. Fixed after it: end shot kept losing the two figures; eye shot showed half a face; opening had too little sky.
- Look test C: sleeves separate, folds real, no trousers visible in the two views checked. Measured show-through still up to 0.45% of points (2.3 cm Mara, 4.8 cm Ilo at worst), so B1.3 and A8.2 stay open until checked frame by frame.

## First finished-look frames (17 small stills, one per shot)
- Found: every dark shot was lit by the bright day sky of the first frame (the renderer caches skies by file name). Fixed with a new name per frame; tested on the volley shot.
- Found: black checkerboard on house fronts (wall pieces on exactly the same plane). Fixed by offsetting them 8 mm.
- Hands: fingers now bend at three joints on both performers; wrists meet within 0.5 mm in all holding shots tested except "found" (10 mm, open).
- Open: eye shot misses the eye; sky too washed out; clouds are blobs; harbour empty; no crowd, fire, smoke or flashes yet; ascent blur shows steps; lit windows pure white.

## Sun coverage measured by ray casting (48 rays over the sun's real 0.53 degree disc)
- End of the pier (Ilo's eye): full sun at 27.1 s, 0% by 28.9 s; the last fall from 87% to 0% takes 0.9 s. Start of the pier: 28.6 to 29.8 s. Street: 29.5 to 30.7 s, with one 14% leak at 31.6 s. Evidence for A2.2 and A2.4 (under 3 s at any one spot). The rise itself keeps its 30 m/s.
- Eye shot started at 30.2 s, after the sun was gone. Moved to 27.3 s so the dark crosses the eye 0.7 to 1.6 s into the shot.
- The run was 8 s in one shot and four shots in a row looked down the same street. Split into "run" (4 s, retreating) and "side" (4 s, racing alongside). Film is now 18 shots, still 86 s.

## Three new shots (stare, face, wide) and the attack pass
- Added A4.11 to A4.15 and A13 to the list for the new shots and the request to make the attack cinematic.
- FAIL B2.1: the film is now 100 s and the list says 75 to 90 s. The rule stays; the cut has to come down.
- Stare, first frame in the scene: FAIL. Skull cropped so tight it does not read as a face, eyes look like lamps. Reframed wider (66 to 44 mm), eyes rebuilt as a burning iris with a slit. Not re-rendered yet.
- Face, first frame in the scene: FAIL A2.7, almost black. Lit by a warm source from the devil's direction and a cold one from the sky; second frame readable but orange and flat. Key moved further to the side. Not re-rendered yet.
- Wide, second frame: devil, city, gunfire and reflections all read in one picture. FAIL: right half of the frame empty. Reframed. Not re-rendered yet.
- Throat gun shot, wet road, new car paint and glass: written, not yet seen in a picture.
- Sound of the new shots: near-silence before the volley -66.4 dB, first volley -14.6 dB, 51.8 dB apart (A4.2 needs 20). True peak -1.67 dB. Measured only, not heard.
- Grading of test f8 failed once because it loaded an older effects library; graded again with the right one.
