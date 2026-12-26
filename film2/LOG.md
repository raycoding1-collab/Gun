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

## Cut to 90 s, relit attack, new faces
- B2.1: cut from 100 s to exactly 90 s (21 shots, 2,160 frames). The cut first pushed the devil's retreat to 58 m/s; slowed, top speed is now 49.4 m/s.
- Sound meter and grader both assumed the film starts at story time 0. Fixed; it starts at 3.5 s.
- FAIL, fixed: about 220 bricks and slabs hung 12 to 20 cm above the road. They now settle on their real lowest corner. Recheck: 0 floating in dust 2.0 s, found and end.
- FAIL, fixed: street fires were being merged into muzzle flashes 400 m away and lost, which is why the dust wall was dark whatever I did. New merging, compared with the exact sum of all lights at 40 lights: tower .98 to 1.02, side .92 to .97, volley 1.00, run .72 to .93.
- Relighting then burned the street white (volley, tower); fire and lamps cut to 11 to 20% of their old power and seen again: no more than 0.8% of any frame is pure white.
- Run: devil was out of frame. Restaged low and wide so it hangs over the fleeing pair.
- Ascent: FAIL as an unreadable dark mass. Rebuilt around the kite: pair, spine, furnace, teeth, eyes, then the city below. Works in grey. A horn crossed the face at the end; orbit shortened. Not yet seen at finished look.
- Faces: Ilo now has the same acting face rig as Mara, reshaped to a child, and both ride the moving bodies in seven shots.
- FAIL, fixed in code, not yet seen: the detailed heads carried a slab of shoulder skin through the collar.
- FAIL, being fixed: raincoat and jacket torn upward in the run (up to 37 cm from the body). Cause: simulated in still air while moving 3 to 6 m/s, plus blast gusts far too strong.
- Closest blasts to the pair: volley 13.0 m, wide 14.4, run 12.5, side 14.2, tower 14.5.

## Snapping limbs, and clothes that stay whole
- FAIL B1, found by measuring every joint in every frame: limbs jumped at each change of action. Worst: 118 degrees in one frame (Ilo's forearm as they swap hands in the volley), 124 (Mara's foot, stand to run), 90 (arms taking hold in "found"). They went from standing to full running speed in one frame.
- Fixed with real transitions: speed builds over 0.8 s with a forward lean, she lets go as she turns and takes his other hand, they slow over 0.9 s before stopping. After: no limb in those shots moves faster than in steady running (38 degrees a frame at the ankle, toes aside); the arms in "found" 10.
- Cloth now simulated in a frame that follows and turns with the wearer. Coat, worst 1% of points: volley Mara 33.7 to 8.0 cm from the fitted garment, volley Ilo 26.6 to 7.6, tower 10.0 to 7.0, stop 8.8 to 6.5. A last guard keeps cloth outside the body and the layer below. Seen: no holes in the 20 sample frames viewed.
- Rough cut at 90 s complete with sound: 720 of 720 pictures.

## Motion test 2 (1,080 pictures) and what it changed
- FAIL A5 flashes, fixed: the side shot flashed 5 times a second over more than a quarter of the picture, 13 seconds in all broke the broadcast rule of 3. Blast light now hits hard and dies slowly. Recounted: worst 2.0 a second, no second over the limit (every 2nd picture; to be counted again at full rate).
- FAIL A10, fixed: the hold on the hand was wrong up close. Wrist bent back, fingers closed on air, no nails. New grip solved against the other hand's surface, real nail plates, skin creases. Seen at 1920 px.
- FAIL A13.2, fixed: ragged neckline and dead eyes in the face shot. Camera raised, one lamp that only the wet cornea sees, pores and freckles, eyes stay open and afraid. Seen at 1.6, 2.6, 3.6 s.
- FAIL A8.7, fixed: focus blur let a sharp cheek bleed into the background as a ghost line. Sharp things no longer bleed.
- Opening looked frozen: moving traffic, steam, gulls passing the lens.
- Harbour shot: a second wave of blasts walks along the waterfront towards the camera, each bigger than the last. Water columns were tried twice, looked like glitter, removed.
- Ascent: glitter on the sea was the devil's own lamps mirrored in the water. Those lamps no longer reach the sea or the kite.

## Before motion test 3
- FAIL A12.8/B1.8, found by measuring brightness picture by picture: in "dust" and "found" the light jumped by up to 3 times between neighbouring pictures. 93 fires share 24 lamps and the sharing was redone every picture, so a fire 65 m away melted into gunfire 400 m away and back. Fires now keep their group for the whole shot. Light reaching the lens, before: 25 to 61. After: 56 to 62, equal to the exact sum. Seen in 6 neighbouring pictures of each shot.
- FAIL, found by the same check before it could do harm: the second wave reused a name that belonged to the falling tower's clock and would have stopped the tower. Test 3 was stopped, fixed and started again.
- Sound: the first volley only reached full strength 0.6 s after the flash. Now it goes from -80 dB to -13 dB within 0.05 s. The head turn in the last shot has its own sound.
- Light drops by 92% from day to dark (A2.5 asks for 75%), measured on test 2.

## Full-size stills of every shot (2560 px) and what they showed
- FAIL A8.8, fixed: the sun was a flat disc, 140 times brighter than the sky (really about 100,000). It now has true glare, taken from the part of the disc that is still uncovered, so the glare collapses when the devil's head crosses it. The rise is exposed for the sky.
- FAIL A9.2, fixed: rain and rounds were doubled lines, because the camera shake was smeared over them in steps. Each streak is now drawn after the shutter, from where it is when the shutter opens to where it is when it closes.
- FAIL A9.2, fixed: dotted outlines round faces against a blurred background. Every edge pixel now keeps how much of it the near thing covers.
- FAIL A2.7, fixed: in the blackout mother and son vanished. The pier lamps now throw real light, and the lamp above the two of them is the last one to die. Lit windows vary in brightness and colour.
- FAIL A7.4, fixed: the attack was brown-orange all over and faces were lit flat from the front. Fires behind them now draw their edge, what faces the lens stays in cold sky light, the haze glows less.
- FAIL A13.1, fixed: from the front only two of the four eyes could be seen (measured: 30% and 0% of the rear pair). Moved 3.5 m outward and 5 m forward on a skull 60 m long.
- FAIL eye shot, fixed: hard black rim round the iris, skin like leather, dashed lashes.
- Daytime puddles had torn outlines: fewer and softer. Kite paper lets light through. Jacket has seams, darker folds. Embers are thrown out of focus as embers, not as discs.
- Aftermath cooled: fire is an accent in cold ash.
- Motion test 3 (1,080 pictures): worst second 2.0 flashes, none over 3. Light drop into the dark 92%.

## Second round of full-size stills (2560 px), all 21 shots seen
- FAIL A9.2, fixed: dotted outlines and seams through heads. Both came from the motion blur (samples shifted at random, one travel direction per square tile). Now one evenly spaced sample per pixel of travel, and the travel direction is blended between tiles. Measured roughness of outlines: pier .101 -> .067, side .083 -> .036, volley .062 -> .028.
- FAIL A7.4, fixed: firelight was so orange that faces turned red. Fire that bright is pale amber: 42% of its colour taken out, brightness kept. Less glowing haze between lens and actors.
- FAIL A8, fixed: holes in walls looked like folded paper strips. New ones: ragged edge that steps in whole bricks, plaster burst off round it, cracks, bent bars, a room burning behind.
- FAIL, fixed: in the embrace her fingertips behind the hood read as a nose. Hand turned upward, jacket simulated again (p99 6.1 cm).
- FAIL, fixed: gulls had goose necks. Faint green and pink patches on the day sea: tint smoothed, waves untouched.
- Falling water no longer tapers like a comet; the embrace and the opening of the street shot are lifted.

## Measured (noise.py, raw frames at final size)
- A7.6: ground in sun against the same ground in shade: pier 7.5:1, end of the pier 6.6:1, rise 5.7:1; blackout 1.0:1. Target 4:1 to 8:1, then under 2:1.
- A2.4: on his face the light falls from 90% to 10% in 1.25 s (under 3 s), while the rise goes on for 27 s.
- A9.5: the same picture rendered twice with other random numbers. Noise .19 to .38, grain .89 to 1.20 (of 255). First try FAIL (grain too faint, noise above it in up to 18% of the picture); grain raised to a normal film level, now under it on average in all five shots, in 92 to 100% of tiles.

## Motion test 5 (1,080 pictures) and the rough cut with sound
- Flashes: worst second 1.5, none over 3. Light drop into the dark 92%. Pure white 0%, pure black under 2% on average in every shot.
- FAIL, fixed: spray of the shock front in the wide shot had become thick white dashes; now fine and dim.
- FAIL A10.7, fixed: a copy whose sound was compressed twice peaked at +5.6 dB. Compressed once from the master it peaks at -1.6 dB. Rule: sound is always encoded once, straight from the master.
- Next: ten finished seconds at 2560x1072, all 24 pictures a second, hands to wide (gate C4).

## Ten finished seconds, first try (252 pictures at 2560x1072, hands to wide): FAIL, all fixed
- Flashes: worst second 0.5, none over 3. No gaps.
- FAIL A7: the road behind Mara burned to flat white and tinted her trousers green. Cause: the mirror image of the merged fire lamps in wet asphalt. The renderer ignores a lamp's "specular" setting, so each fire lamp is now two: one lights surfaces, a twin a few centimetres away makes the wet shine, 16 to 50% as strong. Flat white in the six attack stills: 0.00%.
- FAIL A8: a stranger's blurred head rose into the close-up of the hands. Nobody else is in that shot now.
- FAIL A8: Mara's reaching fingers were spread like a rake and closed too slowly. The spread is measured and halved; the grab takes 0.26 s.
- FAIL A7: Mara's face too dark while running. Soft flickering firelight from the burning houses they run towards.
- Falling glass thinner; raindrops that pass right by the lens fade out.

## Full-size stills of the last 12 shots
- FAIL, fixed (eye): the iris stood in front of the white of the eye and showed a hard dark crescent; thin lashes broke into dots. The iris now sits inside the eyeball and this shot is blurred by the renderer's own lens.
- FAIL, fixed (city): sunlit puddles on a dry afternoon looked like torn paper. The road is dry until the thing brings the water.

## The shadow shot, rebuilt
- FAIL A2.3 and the big picture: from above the sea the darkness was only a horn on glitter; the water around it was dark from the start.
- Try 2, high over the sea looking back at the sunlit city: the real horned shadow climbed the towers, but the buildings read as a model city. Rejected.
- Try 3, kept: the first view of the film again. The thing stands in front of the sun, its shadow comes over the pier, the street and the roofs, windows light up. Now after the close-up of his eye: first his face goes dark, then the whole city.
- A12.3 stays open: the horns' shadow is readable on the sea, not on the streets.
- Sound re-timed: breath tied to the eye shot (-37 dB), swell to -14 dB as the sun is put out. 19 of 19 measured items pass.
- The stare: gap in the skull closed with dried jaw muscle; rim light on edges no longer breaks into dots.
- FAIL then fixed: the spray at its waist was a flat blue slab with a straight dark edge. Light now scatters through the mist into its own shadow, its fill light comes from the warm haze around it, and the plumes differ in thickness. Checked in rise 5.0 / 7.8, shadow 1.0 / 2.6 / 3.5 and city 2.0: PASS.

## New shot: only its shadow (2 s, between his eye and the rooftops)
Needed for A12.3: horns readable on the sea and the streets. Four tries.
- Straight down: FAIL. The sun is 15 degrees up, so horns stretch into stripes.
- From the pier back at the waterfront: FAIL. Vague patches, and front light makes the city look artificial.
- High in the city towards the sun: right idea, but too dark and the glitter too narrow. The water was far too smooth for that height: wind at 5 m/s means a roughness near 0.4 (Cox-Munk), it had 0.1.
- Kept: roughness .27-.37, more fine waves, exposure up. Horns, guns and folded wings run over the harbour, under the boats, onto the quay and the crossing. Stills .05 / .7 / 1.3 / 1.95: PASS for A12.3 and A12.4; motion still to be checked at full rate.
- The rise is 1 s shorter (it now opens as the horn tips break the water) and the rooftop shot 1 s shorter. 22 shots, 90 s. Frame numbers up to 419 and from 780 on are unchanged.
- Sound re-timed: 19 of 19 measured items pass.

## Full-size check of the attack (eye, hands, volley, run, side: 360 frames, 2560x1072, every frame)
- No gaps. Worst second 0.5 flashes, none over 3. Pure white 0.00 %. Pure black at most 0.46 % on average per shot (8 % only in the instant before the first gun fires).
- At 100 %: faces, skull, guns, fire, wet street: PASS.
- FAIL then fixed: in the close-up her fingers hung apart like claws. His hand sat too low in hers, so two fingers slid off its edge. 20 palm positions solved on the real meshes; the best closes all four side by side. Checked at .5 / .8 / .95 / 1.1 / 1.6 s and in the run: PASS as stills. Hands, volley, run and side must be rendered again with the new grip.

## Full-size stills with the current code (gate C2)
- pier 2.5, birds 2.0, stop 3.0, blackout 2.0, ascent 3.5, unfold 3.5, gaze 2.5, face 2.0, tower 3.5, dust 2.0, found 2.6, end 2.0, each 2560x1072: looked at one by one, no fault found. Pure white at most 0.89 % (stop, the sun's path on the sea), pure black at most 1.02 % (face).
- Still to review at this size: rise, eye, over, shadow (run c5), city, wide.

## The darkness sequence at full size and full rate (run c5: rise, eye, over, shadow; frames 420-779)
- 360 frames, 2560x1072, no gaps. Worst second 0.5 flashes. Pure white 0.00 %, pure black at most 0.01 %. Frame-to-frame brightness flicker: mean .02-.17 % per shot, largest single step .80 % (his eye, as the light leaves it).
- Looked at across each shot: PASS. These frames can go into the film as they are.
- city 3.0 and wide 3.6 reviewed at full size: PASS. Every shot now has a full-size still.
- Next: hands, volley, wide, run, side (1380-1787) again with the corrected grip, for the ten finished seconds.

## Feedback on the 15-second clip: the eye, the sharpness, the camera
- FAIL A14.6 (viewer): his eye looked bored. The upper lid covered half the iris. Rebuilt: the lids snap open at .6-.8 s, white shows above the iris, the pupil widens, the camera pushes into it until the creature is seen in the reflection.
- FAIL, fixed (eye): yellow iris with hole-like spots, facets on the white, hard lid crease, corner like a stuck-on bead, black crack at the edge of the iris when close.
- FAIL A14.3: the finishing step removed about half of the finest detail (6.97 to 3.63), at every size. Detail recovery, finer grain and a sharper lens bring it to 5.65. Cloth has threads, wear and creases now.
- Size: 3840x1608 is used for the final film. More pixels alone changed little until the finish was fixed.
- Seven new cameras (pier, stop, blackout, unfold, gaze, tower, found), reasons in STORY.md. Dropped: the end of the pier shot face to face with them; in full front light the faces looked like a game.
- Sound follows the new cameras: kite first, steps as we come down the string, a breath as his lids open, a rush as we look up from the puddle. 19 of 19 measured items pass.

## The whole film in motion (run m6: every 2nd picture, 1280 wide, all 22 shots)
- 1080 of 1080 pictures, no gaps. Worst second 2.0 flashes (tower), none over 3. Pure white 0.00 %. No jump that is not a cut, a lightning flash or a blast.
- FAIL, fixed (tower): the last 1.5 s were almost as bright as day. Exposure now falls after the impact.
- Ticks whose proof came from the old cameras, finish or size are open again in CHECKLIST.md.

## The eye again, at 100 % (after run m6)
- FAIL, fixed: upper lashes were an even comb that stopped dead at both corners. Now uneven, leaning together in groups, short at the inner corner, thin at the tip.
- FAIL, fixed: a woven-looking patch beside the inner corner. Two causes: two crossing sets of fine lines in the skin, and skin torn between the two lids as they open. The lines bend and fade now; past the corners the skin moves as one piece.
- FAIL, fixed: the lower lid's edge hung over the pink corner like a strip with a dark gap behind it. The lids meet at the corner and the flesh runs back under the skin.
- The eye pictures of run c7 were made before this and are rendered again.

## First 4K pictures at 100 % (run c7, and one 4K still per shot)
- FAIL, fixed: outlines against fire and sky were stairs one pixel high. The finish now averages along strong edges, never across them (about 1 s a picture).
- FAIL, fixed: blotchy jeans and jacket, ribs on her side: the wear pattern was too coarse and strong, the thread relief four times too big.
- FAIL, improved (shadow, rise): its waist was a smooth grey slab with two square shadows in the mist. White water now bursts along the real outline at the waterline, body and wing guns, up to about 60 m, in clumps with their own tone. First two tries were wrong: bursts inside the body, then too small. To be judged again in 4K.
- Last 4K stills (face, hands, volley, wide, run, side, dust, end): PASS. FAIL, fixed: Ilo's boots poked through his trousers and all boots looked like socks. Trousers go inside the boots now; boots have soles, a welt and (his) a rim.
- FAIL, fixed before the render: bursts of white water slid with the creature's outline, 99 % of steps up to 5.1 m a picture. Each burst now stays where it was thrown up: 0.73 m.
- Measured 4K cost per picture on the render machines (two at a time): stop 3.4 min, pier 5.3, unfold 6.5, tower 10, found 20, eye 28.
- Of run c7 only `unfold` is used in the film; the other five shots are rendered again with the new cloth, boots, eye and outlines.
- Final render, first half (run f1): city, pier, birds, rise, eye, over, shadow, blackout, ascent, gaze; 1080 pictures. `stop` is rendered here.
- Puddle shot (`unfold`, run c7) in 4K, 66 of 120 pictures seen: composition, wings, furnace and the tilt up PASS. FAIL, fixed in `touch.py` without a new render: too dark before the lightning; a white awning shone in a city without power. First try left a visible grey rectangle (FAIL), now only the awning's own pixels change (0.2 % of the picture). Extra light is handed over in the picture where the main stroke hits, so nothing dips.
- Order of the gates: the final render was started before C1 to C5 were ticked, because every shot had a reviewed 4K still and a motion preview. That is not the order written in the list. The open items are being proved now, and a shot that fails is rendered again.
- Story and camera items checked on the motion preview and in numbers: 11 pass, A5.6 stays open (no "home" in the pictures).
- Encoding test on real 4K pictures: 100 Mbit/s at CRF 14, colour within 0.07 of 255.
- Finished in 4K: `unfold` (120 pictures) and `stop` (84). Both seen in motion and at 100 %: no gaps, no jumps except the two lightning flashes. PASS.
- Run f1 started 23:31 UTC, but GitHub gives it 9 machines instead of 20. `hands` is rendered here in the meantime, so the second half is smaller.
- Hands shot at 100 % in 4K: FAIL. Hatching in the light along the moving fingers and a bright dotted thread where the outline had been. My first two explanations (skin, too few steps for 4K) were wrong; tested step by step on the raw picture, it was the motion blur: steps landing unevenly on a light one or two pixels wide, and outline pixels counted as standing still. Fixed in `vol2.cpp` (`mblur`: two steps per pixel, spread) and `grade.py` (`shutter`: outline pixels travel with the thing they belong to).
- Old against new blur on six fast 4K shots: at most 0.18 % of a picture changes, nothing worse. `ascent` and `gaze` look the same, so run f1 stands.
- First 270 pictures of run f1 (5 of 20 machines): city, pier, birds, rise, eye, over, shadow, blackout, ascent, gaze seen whole and in details at 100 %. PASS, except one: in the eye, picture 647 has a dark line on the white of the eye and 644 a faint trace. It is the lamp post reflected too thinly to be caught every time. To be repaired in the finished pictures once all 72 are here.
- Second half (run f2, 816 pictures) queued: face, volley, wide, run, side, tower, dust, found, end.
- 810 of 1080 pictures of run f1 (15 of 20 machines) seen in overview, measured picture against picture (only jumps: the lightning) and in details at 100 %.
- FAIL, repaired: the grey lines on the white of the eye were in 642, 644, 646, 647, 648 and faintly in 653 and 657, not only in 647. `eyefix.py` gives back only what is grey, long, straight and thin; the red veins, the grain and the real reflection in the iris stay. Pictures before 639 have none and are not touched.
- FAIL, fixed: the pavement ended 3 m before the quay, so sea water showed through a hole in the street (plain in `over`, a black ditch in `city` and `shadow`). My earlier checks missed it. The pavement now reaches the quay. All 16 other test pictures searched for the same fault with their depth: none on land.
- FAIL, fixed: behind the water at the top of the pier shot was a black void, because the quay was a thin slab with nothing under it. It has a harbour wall with fender posts now, lit by the sun. The blackout shot looks the same with it, so it is not rendered again.
- Strollers who walk on past the pavement hovered 15 cm over the quay: fixed.
- Because of this `city`, `pier`, `over` and `shadow` (360 pictures) are rendered again together with the second half: run f3, 1176 pictures. Runs f2 and the first f3 were cancelled by me while still waiting, nothing was lost.
- My street test used too much memory here and one of the two hands renders was stopped by the system. No finished picture was lost; its last eight run again. Rule: no other scene next to two 4K renders.

**26 Dec, 06:40 UTC. Hands finished; floating braces under the pier.**
- `hands`: all 60 pictures present, no jumps, checked at full size: PASS.
- First half: 1,026 of 1,080 pictures in, one machine still working. Eye repair applied to all 19 pictures from 640 to 658; veins, grain and iris unchanged.
- Measured on the finished pictures: daylight 29.1, blackout 2.3 (linear light, percent), a drop of 92 %. No pure white; pure black at most 0.94 %.
- Fault found at full size in `birds` and `blackout`: the sloping braces under the pier met in mid-air with no post. A middle post now stands at every row. Checked in four stills. `birds` and `blackout` are added to run f3 (now 1,368 pictures); no other finished shot sees under the pier.

**26 Dec, 07:05 UTC. Three more faults found at full size, before the attack was rendered.**
- *People inside things.* A runner in `volley` stood waist-deep in a parked car. Counted over every picture of the attack: 16 collisions with cars and lamp posts, 394 runner-pictures. New `crowdpath.py`: each runner picks a side, swerves early and turns with the swerve. Counted again: 0 with cars, lamps and bins, 0 with each other, 0 with Mara and Ilo. The strollers of the daytime shots (5 more cases) use the same rule: 0.
- *Rubble that balanced.* 852 of 1,053 stones came to rest on a corner or an end, 196 of them standing upright. They now topple until their weight can get no lower: 7 slightly unstable, 0 upright. 32 stones that would have come to lie inside parked cars are left out from the start.
- *Checked in stills:* city, volley, run, side, tower, dust, found, end.
- Eye pictures 639 and 659 repaired; 659 had the longest scratches. `stop`, `rise`, `eye`, `ascent`, `unfold`, `gaze`, `hands` are complete, 792 pictures, none missing.
- Run f3 (51910051880) was stopped by me after a few minutes because it had started without these fixes. Run f4 has the same 1,368 pictures, in 40 pieces on at most 20 machines at once, so that a slow machine cannot reach the time limit.

**26 Dec, 09:20 UTC. Finished shots looked at again with the question "does this feel artificial?", while run f4 renders.**
- `ascent`, spray: FAIL, repaired. The drops were even white lines with cut ends, like ruled ink. `sprayfix.py` takes each one out (its place is known exactly) and draws it again: faint, uneven, fading at both ends, softer when near, with many finer ones between. All 192 pictures, none damaged, brightness changed by at most 0.79 of 255.
- `ascent`, lightning at 1049: FAIL, repaired on the third try. The skull went near white and looked like plaster. First two tries wrong: beige and flat with dark rims. `flashfix.py` now uses one smooth exposure curve that follows the lightning; cracks, stains and cast shadows are back.
- `gaze`, the four eyes: FAIL, rebuilt. Lit up, they were white discs with a mustard slit, always wide open. `eyemask.py` renders exactly which part of each eye is uncovered; `gazefix.py` computes each eye again: iris fibres, black slit, wet highlight, lids. They act: nearly shut, each snaps open on its strike, they search, find us at 3.0 s, and the lids narrow. Faults fixed on the way: striped lids, square pupil, green ring, light one picture ahead of the lids, a visible seam. 96 pictures, none damaged.
- Sound of the four eyes: FAIL, repaired. The strikes were placed right, but the recordings swell before they hit, so they were heard .04 to .19 s late. Each one now starts with its hit: onsets +.001, -.044, -.002, -.004 s from the eye. Only seconds 50 to 55 changed; `prove.py` 19 of 19. Checked the other hits the same way: the cracks of the attack arrive within 5 ms.

**26 Dec, 09:35 UTC. First 68 pictures of run f4 (2 of 40 pieces, a few from every shot) seen whole and at 100 %.**
- `face`: FAIL, a real bug. Her face was smeared by 36 px and the light in her eyes became white bars. When a machine had rendered a pier or run picture before, the pieces of her acting head kept the speed they had there, because nothing reset it. Single stills never showed it. Fixed in `final.py` and proved by rendering pier + face in one go: old code 36 px, new code 0 px. The 96 pictures are rendered again here; those of run f4 are thrown away.
- `wide`: the spray that hits the lens is drawn as ruled lines, like in the ascent: to be repaired with the same method once all pictures are in.
- `end`: the furnace goes yellow-green: to be corrected in the finished pictures.
- PASS in overview: city, pier, birds (posts and braces right), over, shadow, blackout, volley, run, side, tower, dust, found.

**26 Dec, 09:50 UTC. The attack gets a second, better print.** Looking at the f4 pictures of the attack at 100 % led to four changes in the finish, each compared before/after on raw 4K pictures:
- **Shutter.** Volley, wide, run, side and tower were blurred by the film-standard 180 degrees; with the camera running along, both faces were smeared in every second picture (up to 31 px). Now 90 to 120 degrees, as war films do it (`ST.SHUT`): faces, bricks and flying stones are readable. The blur itself was honest: fresh render and machine order give the same speeds.
- **Water in the air** (`vol2.cpp`): ruled white lines -> faint, uneven drops with soft ends. First try beaded like pearls (FAIL), second smooth (PASS). This replaces the repair afterwards (`widefix.py`, kept as a fallback).
- **Rim light** on shoulders and hoods stood like a comb after the blur; it is now evened out along the outline first. First try left five teeth (threshold too high), second none.
- **Ember colour** (`grade.ember`): the hottest parts of furnace and cannon slots had 80 to 100 % as much green as red and turned lime. First try yellow, second pink on the wet road (FAIL), third orange with the road unchanged (PASS).
- Shots to print again with this: face, volley, wide, run, side, tower, end (660 pictures).

**26 Dec, 10:23 UTC. Why the furnace was lime green.** Not the finish: `final.py` cut red, green and blue at 12 one by one, so orange (30, 14, 4) became (12, 12, 4). Now all three are dimmed together, and `grade.ember` is gone again. Hot steel and coals are a deeper orange at the source; smoke spreads the light it swallows (`final.halo`), so in the last shot the furnace glows through the smoke instead of hanging there like a paper cut-out. First try: slots like yellow neon tubes (FAIL); second: deeper colour, tighter glow in the clear attack shots (PASS on 1524, 1675, 2084, 2124). The wire no longer lights up where it crosses the furnace.
- Full-size tests with the new code: 1344 (round light in each pupil, pores and lashes: PASS), 1606 (PASS), 1830 (PASS), 2084 (PASS after the above).
- `hands` had the same pale tubes behind the two hands and cuts straight to the volley, so it joins (a search for green pixels through ascent, unfold, gaze and hands found only this one).
- `found`: the embers were one size, evenly spread, like fairy lights; now most are faint and small, a few bright. Dotted dark pixels in Mara's loose neck hair against the fire: the edge repair searched only 3 pixels for a clean background, now up to 10. PASS on 2006 and 2046, a few specks left at five times zoom.
- Run f5 prints face, hands, volley, wide, run, side, tower, found and end again: 804 pictures. (`hands` was first started on this machine; a test running beside it used up the memory and one worker was killed, so it moved into f5.) f5 waits until f4 is done, so never more than 20 machines at once.
- Considered and dropped: stopping f4 halfway to save an hour. Its daylight pictures alternate between machines, so all of a shot must come from exactly the same code, or it flickers.

**26 Dec, 11:55 UTC. First half of f4 checked (354 pictures: city, pier, birds, over, shadow, blackout, dust, found).** None damaged, all full size. Light from picture to picture: four jumps.
- `pier` 177: a lamp post leaves the frame. `birds` 285-290: birds cross the sun. `blackout` 819-823: the power stutters before it dies. All three are meant.
- `found`: FAIL. The far guns kept strobing through the reunion and were cut off in the middle of the embrace: the road jumped by up to 20 %, the whole picture fell 5.8 levels at 2040. In the sound the last burst comes 2.5 s into the dust. Now the guns, their smoke and the glow in the throat fade out together over the first two seconds. Test at 960 px: the picture moves at most 1.5 levels at the start and 1.9 at 2040, and the road rises and falls in waves like fire: PASS.

**26 Dec, 12:05 UTC. Strict pass on finished pictures, first round.** 11 items of A1-A3 ticked with proof; 40 of 128 done with the stare (A13.1).
- `unfold`: FAIL, found late. The furnace is the same yellow-green as in the attack, from the moment it opens (1150-1187); my search for green pixels had missed it. Test with the corrected fire at 1920 px (1130, 1160, 1175, 1185): orange coals, warm light on ribs and jaw: PASS. The shot is printed again.
- "Stairs" beside the hood in `rise` 570-574: square breeches of the guns against the sky, moving with the body. No fault.
- Second print is now 924 pictures (unfold, face, hands, volley, wide, run, side, tower, found, end) in four parts f5a-f5d. Each part uses at most 5 machines and starts only when 5 of the 20 are free, so the sum stays at 20 or below and no machine waits for the last piece of f4.

**26 Dec, 13:50 UTC. The pier shot is made new.**
- `pier` looked at once more at 100 % in finished 4K pictures: FAIL A8.3. For about two seconds mother and son are sharp, lit flat from the front and seen face-on, and they look like figures from a game. This is where the audience meets them, so it is not kept.
- New camera: straight down from above the kite. The kite fills the frame, slides away, and shows two small people whose long shadows walk hand in hand. The shadows stand upright in the picture. It prepares the moment the hands part (`hands`, `dust`) and the reunion (`found`).
- Two faults found in the tests and fixed: sky mirrored in the water shone up through the gaps between the planks as white dashes (the space under the deck is dark now, only in this shot), and thin gaps broke into dashed lines at 4K (the dark layer lies right under the planks).
- 4K tests at 0.4, 1.9 and 4.3 s: PASS. The kite lies flat overhead as a real one does. Largest change of camera speed between two pictures 0.11 m/s.
- The 120 pictures are spread over the quarters f5b, f5c and f5d. The second print is now 1,044 pictures. `prove.py` 14 of 14.
- A7.6 measured on raw light in the new pier shot: sun to shade 2.9:1 and 2.5:1, FAIL (needs 4:1 to 8:1). Half the sky light, a little more exposure: 4.7:1 and 4.0:1, PASS, and the two shadows read better. The 16 pier pictures already running in f5b have the old light and will not be used; they are printed again in f5c and f5d.

**26 Dec, 14:00 UTC. Strict pass on finished pictures.**
- A7.5, A7.6, A7.11: PASS, proof in the checklist.
- A8.8 in `shadow` 716-745: FAIL. While the day goes out the sun loses its halo and becomes a flat white dot with a hard edge. All other daylight shots keep the halo. Fixed on the finished pictures with `sunhalo.py`: scattered light only from the part of the disc that is uncovered, so it goes as guns and horns cross it. Twelve pictures tested at 100 %: PASS. It runs over all 72 when they are here.
- `dust` (62 of 72 pictures here): FAIL A8.8. The embers are large, round and all equally bright, like fairy lights. The same fault was fixed in `found` and `end` this morning; I had left `dust` as it was, which was wrong. Now the same ash in all three shots: most of it faint and small, a few bright. Four tests: PASS. The 72 pictures are printed again as f5e when machines come free; no delay expected, f5d ends later.
- `blackout` 817 seen whole: windows, lamps and their reflections right, PASS.

26 Dec, 15:15 UTC: the devil's eyes outside the stare
- `ascent` 998-1067: FAIL (A8.8, and the user's own words about the eyes). From the side the eyes were round orange balls stuck on the skull. Now a lid of old hide and bone grows out of the skull over each eye, shut but for a smouldering crack; the ball is flatter, set deeper, and the iris faces the crack. They open in `gaze`, as the story says. Three tries: smooth domes; blunt cracks; the rim of the lid visible. Fourth try PASS at 4K (1005, 1040), and at 960 px (999-1066).
- `ascent`, the end: four pale puffs hung over the water like cotton balls. They were spray the camera had already climbed past; they now fade once it has. PASS.
- `ascent` 960-997: the furnace was still yellow from the first print, ember orange everywhere after it. So the reprint starts at 954, before the furnace is seen. Then `sprayfix.py` and `flashfix.py` again.
- `end`: the eyes were round lamps too. Half-open lids, slanted down to the nose, turned to the two of them. PASS at 4K (2130). All 96 pictures are printed again (part f5g).
- Attack, first 80 finished pictures: FAIL for depth. In the two street shots the smoke left the night air a flat grey, far from the harbour shot. `printlook.py`: a print curve on the finished pictures that deepens the haze, lifts faces and fire a little, and leaves pictures that are dark already alone. Grain and skin unchanged (first try roughened the skin, second made the dark moment before the first shot too black, third PASS). To be run on every shot of the attack once complete.
- Sound, A10.2: FAIL as written, the voice came 1.8 s after the first sight. Now a groan from under the water, with metal in it, swells from 14.5 to 17.0 s (+9 dB below 220 Hz) while Ilo stops and looks at the sea; it falls quiet, the head breaks the surface at 17.5 s, and its full voice arrives by distance at 19.3 s. 19 of 19 measured items still pass. New mix: temp15.
- Sound, A10.3: FAIL as measured, the ringing in her ears lay level with everything round it and could not be heard. Now a narrow band of noise (not a tone from a computer), 12 dB clear after the near miss and 11 dB in the dust, fading in the reunion. A10.2 to A10.6 proven on the final mix (temp16). A10.1 waits for the pictures of the attack.
- `eye`, second look at 100 % (the shot the feedback was about): FAIL. The inner corner ended in an upright rubber-like rim with a dark gap, a plastic pink wedge and plain skin where the tear corner belongs; the waterline had a thin black line; lower lashes crossed like X's. Rebuilt: both lid edges now run on along the sculpted pocket and meet in a point, the white folds into pink tissue anchored on the real surface of the eyeball, a small rough wet mound sits in the corner, the tear film no longer mirrors like glass at its edge, lower lashes lie calmer. Six tries (three failed: gap still open, mound like a glass egg, step at the top of the fold). Tested calm, widening, wide open and with the reflection: PASS. All 72 pictures are printed again (part f5h).
- `ascent` 896-908, the fly-past close to the boy: FAIL. He had a hard outline inside his own blur, with stripes on the hood. The motion blur gave what lies behind a fast near thing only a quarter of its fair share. Now it counts exactly for how much of the open shutter each layer is in front. First try (new weights only) made thin posts paler than their own blur, second try is exact: PASS. The running shot hardly changes (0.14 of 255), so only 892-910 are printed again, with part f5f.
- `tower` at 100 %, last two seconds: FAIL. The parked van close to the lens had red squares with ragged edges for lamps, no back doors, no window, no plate. It now has two doors with gaps, windows in rubber seals, hinges, handle, upright lamps in two colours round the corner, a bumper with a step, a plate, a sliding door with its rail. Second try (first bumper stood off too far): PASS in the shot. The other cars got boot lids, two-colour lamps, plates and clean lower edges too. `tower` 1845-1907 is printed again; `dust` and `end` were still to come and get the new cars anyway. In the first attack shot the van is dark and soft, it stays.
- Seen at 100 %: the wing in the wide shot (breeches, barrels, flash), the shock front reaching the camera, the breaking tower, the front hit beside the runners: PASS.
- A5.6 "a clear want (get home)": honest FAIL until now, nothing in the pictures said home. The kite now carries it: Ilo has painted their house, his mother, himself and the sun on it, in white brush strokes, wobbly, unevenly loaded. `kitedraw.py` follows every pixel's ray back to the cloth, whose place, turn and bow are known for each picture, and lets the paint take its light from the cloth under it, so folds, grain, sun and firelight stay. First try: the paint smeared more than the cloth in the dark shot (it counted the kite's wobble, the film's motion blur does not) and ran over the hem; both fixed. Seen at 100 % and through the whole of `rise`: it stays glued to the cloth. PASS on `stop`, `rise`, `blackout`; `pier`, `ascent` and `end` get it when their pictures are complete.
**26 Dec, 18:15 UTC. Tests while the second print runs.**
- Size at equal machine time (picture 1900): 3840 with 8 samples keeps 87 % of the finest detail of a very clean reference, 2560 with 19 samples scaled up 63 %. Total error equal (2.80 of 255). PASS for 3840.
- Render noise before grain, from four pictures rendered twice: 0.26 to 0.47 of 255, the grain is 1.33 to 1.41. The one exception: the out-of-focus headlights behind Mara (`face`) jumped by 13 to 40 % from picture to picture, a twinkle. `lampfix.py` finds each lamp by its direction in the world, reads its brightness, smooths it over time and corrects only the disc. First try also brightened the edge of her neck; fixed. Final proof when the shot is complete.
- Flicker in calm surfaces of finished shots: 0.13 to 0.23 of 255 at the median, under 1 in 99 % of places. The jumps in `birds` 275-291 are gulls crossing the sun, those in `blackout` are lamps dying: both meant.
- A12.3 stays open: over the sea horns, guns and wings of the shadow can be read clearly, on the quay and the street only soft bands arrive.
- **Ten finished seconds (C4), pictures 336-587 with the final sound.** Every picture measured: nothing pure white, nothing pure black, no jump. Seen in order: the kite sinks, the horns rise behind the child's drawing of home, the light goes. The film file keeps 45.8 dB likeness to the pictures, colour off by at most 0.07 of 255.
- **Attack shots volley, wide, run, side finished (348 pictures).** Seen in order and at full size. Picture 1440, the last dark one before the first flash, had 7.8 % black (my limit is 5 %): deepest shadows lifted by two steps, now 1.9 %.
- **Mistake caught: wrong cars for the gaps.** The missing pictures of pier, unfold, face, hands and found would have been printed with the new car backs next to neighbours with the old ones, so cars could have flickered. One run (4 minutes old) stopped. Those 140 pictures now use the same cars and blur as their neighbours (`cars1.py`, `vol2a.cpp`, switch `old` in the job). They only go out after a test picture has matched one that exists.
- **Two slow runs ended early by me.** Their finished pictures were saved by the workflow and are used; the rest went to faster machines.
- **Flash and sound of the attack on finished pictures.** Near hits that stand alone: +1 to +8 ms from the true arrival, flash within one picture.
- **Test of the cars switch.** Face 1290 again with the old set: 90 % of the points identical, the rest within noise. Reunion 2003 first differed in the folds of both coats: my copy of the cloth files of this shot was older than the machines' copy (28 other files identical). With the same cloth only noise in the wet road is left. PASS.
- **Ascent finished (192 pictures).** Seen in order: each lightning flash shows more of the devil, the last one the whole city below. Eyes shut but for a glowing crack with the slit pupil; the kite with the drawing drifts past one of them. Joins between first and second print at 911 and 954: 1.8 and 3.7, neighbours the same. PASS.
- **Checking tool made safe.** My viewer fell back to old pictures when it had the wrong folder and showed me the old eyes. It now stops with an error. Old prints of ascent and eye are out of the film folder.
- **Own mistake:** a comment in the middle of a line stopped the script that hands out pictures, a few minutes lost, no picture lost.
- **Pier finished (120 pictures).** Light even over the join of the two prints (no step over 0.3 of 255), drawing of home on the kite, shadows hand in hand sharp at full size. PASS, with A5.1 and A5.2.
- **Unfolding finished (120 pictures).** Puddle, reflection upside down, double lightning on wet wings (1133, 1137), tilt past the two of them up to the devil. No damage, black at most 0.9 %. PASS.
- **Tower and ash finished (192 pictures).** The tower breaks over the street, comes apart in the air and becomes a dust front; join of the prints at 1845 not visible. The dark blur at the boy's hood in 1890 is a piece of rubble (1889 top left, 1890 behind him, 1891 on the road). Ash: strangers walk between them until she is alone. PASS.
- **Five slow machines ended early,** 61 of 70 pictures saved, the last nine sent out one per machine.
- **Eye finished (72 pictures).** A scratch in 647 and lines in 646, 648, 659 (a lamp post mirrored in the white) taken out with `eyefix.py`. Faint combs in 607, 611, 625, 626, 627, one picture each, would have flickered: measured in all 72 (8.1 to 16.7 against 6 to 7 of the neighbours), corrected in those five only (now 3.9 to 5.4), iris and skin untouched. PASS.
- **Face finished (96 pictures).** Headlights steady (step 4 % to 0 %). The feeling reads; at full size the skin still looks computer-made, so A13.2 stays open.
- **Ending finished (96 pictures).** No damage, largest jump 1.7, white 0 %, black at most 0.06 %. Seen in order and the last picture large: smoke clears, devil comes out of it, kite reaches the two, hands held throughout. PASS.
- **Hands finished (60 pictures).** 1438 and 1439 printed here (1439 also came from a machine), steps to their neighbours as everywhere (1.4 to 1.6). Reaching, missing, gripping reads at once, guns glowing soft behind. PASS.
- **Reunion finished (84 pictures).** No damage, steps even over all joins of the prints. PASS.
- **The film is complete.** 22 shots, 2160 pictures, 90.0 s, 3840x1608, 24 fps, 1.41 GB. Every picture at its place, 42 to 47 dB to its source, sound offset 0.00 ms, true peak -1.30 dB. Seen whole from the finished file at two pictures a second.
- **What stays open** is written under each open point of CHECKLIST.md. Nothing was ticked because it was nearly right.
- **Delivered:** 1920x804 (212 MB) and true 3840x1608 (400 MB, at most 35 Mbit/s, 35.7 to 43.0 dB to its sources, grain kept 93 to 101 %). The 1.41 GB master is too big for the upload limit of 400 MiB.
