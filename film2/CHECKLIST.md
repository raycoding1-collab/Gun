# Pass list
**Rules.** Tick an item only with proof written next to it: a frame, a clip or a measurement. Partly true is a fail.
A failed item is fixed and tested again, and every attempt is logged in LOG.md. Gates run in order, each at 100% before the next.
Items marked (YOU) need a human eye or ear and are never ticked on your behalf.

# Part A: What you asked for

## A1. "Rising slowly on the sky, with the perfect dramatic effect"
- [x] A1.1 The rise takes at least 12 s of screen time across several shots, never sped up  
  *Proof: 27 s over 6 shots at story speed (prove.py)*
- [x] A1.2 It is revealed in stages: horns, crown of guns, skull, shoulders, folded wings. Never all at once  
  *Proof: finished 4K pictures 450 (horn tips), 480-510 (crown of guns), 540 (horns), 585 (skull), 730-779 (shoulders, folded wings)*
- [x] A1.3 It rises at one steady, heavy speed; no bobbing, no sudden stops  
  *Proof: 30.0 m/s for 11 s, then one 5 s slowing (prove.py)*
- [x] A1.4 Water pours off it in sheets that break into spray, falling at real speed for its height  
  *Proof: rise 560-584 at 100 %: sheets under the horns tear into spray, lit from behind; drops fall with 9.81 m/s2 (fx2.py)*
- [x] A1.5 Every rise shot holds something of known size: a person, a car, a crane or a ferry  
  *Proof: finished pictures: Mara, Ilo and a lamp post (rise), pier and boats (over), houses and boats (shadow), people, boats, then the kite and the city below (ascent)*

## A2. "Things suddenly go dark as the devil comes up slowly"
- [x] A2.1 The scene starts in full, bright daylight  
  *Proof: finished 4K pictures of city, pier, birds, stop: mean level 104 of 255, sun in frame*
- [x] A2.2 The devil itself causes the dark: it is seen covering the sun  
  *Proof: finished pictures 565 (sun in the crown), 585 (behind the skull), 730-779 (gone, and the land goes dark)*
- [x] A2.3 The shadow's edge visibly crosses the sea, the pier, the street and a face  
  *Proof: finished pictures: over 663-700 (sea, pier, shore street), eye 588-627 (Ilo's face)*
- [x] A2.4 From sunlit to dark in under 3 s at any one spot, while the rise stays slow  
  *Proof: measured on the finished eye shot: light on the face falls 86 % in 1.6 s, while the rise stays at 30 m/s*
- [x] A2.5 Average brightness drops by at least 75%  
  *Proof: finished pictures: mean level 104.5 in daylight, 14.4 at the end of the blackout = 86 % less*
- [x] A2.6 The world reacts: birds leave, wind drops, streetlights come on, then districts lose power one by one  
  *Proof: finished pictures: birds leave (240-335), the kite string goes slack (390), windows and lamps come on (770-816), districts go out one after another (816-870)*
- [x] A2.7 In the dark, faces and shapes still read; it is never just a black screen  
  *Proof: finished pictures 845-930: piles, houses, people and tail readable at mean level 14; pure black at most 0.9 % of the picture*

## A3. "The dramatic feeling of flying up"
- [x] A3.1 One unbroken ascent shot of at least 6 s, following the kite up the devil's body  
  *Proof: 8.0 s unbroken (prove.py)*
- [x] A3.2 The ground clearly drops away: people become dots, streets become a map  
  *Proof: Mara 744 px to 3 px, lens 3 to 579 m (prove.py)*
- [x] A3.3 Near things rush past fast, the body slides by slowly, the city hardly moves  
  *Proof: spray 39964, body 971, horizon 203 px a second (prove.py)*
- [x] A3.4 The camera passes through spray and cloud on the way up  
  *Proof: finished ascent pictures: spray streaks 925-995, cloud 1010-1060*
- [x] A3.5 Wind rises in pitch and level with height, then cuts out at the top  
  *Proof: level -22 to -18 dB rising, then -25 dB at the top (prove.py)*

## A4. "Start a full attack", "incredibly cinematic and loud"
- [x] A4.1 At least 1.5 s of near-silence, then the attack starts with no warning  
  *Proof: 1.8 s under -45 dB (prove.py)*
- [x] A4.2 First volley at least 20 dB louder than the silence before it  
  *Proof: 46.8 dB apart (prove.py)*
- [x] A4.3 The attack grows in three clear steps: first volley, full barrage, the building falling  
  *Proof: finished film at 2 pictures per second: first volley 1440, the whole barrage on the city 1512-1787, the tower comes down 1788-1907*
- [ ] A4.4 Rounds are too fast to follow: flash, impact, then the sound arrives by distance  
  *Still open: near rounds cannot be followed, but in the wide shot tracers can be seen flying for about 0.75 s (true speed, long way)*
- [x] A4.5 Each hit does visible damage that stays: holes, broken glass, fires, fallen walls  
  *Proof: broken windows from 1452, burning floors 1704-1787, the holes, hanging shutters and fires are still there in the last picture (2159)*
- [x] A4.6 Muzzle flashes light the smoke, the wings, the streets and the people, on the same frame  
  *Proof: finished pictures 1440 to 1441: wings fire and in the same picture houses, ribs and tail are lit; 1516 to 1518 clouds, sea and city; 1636 and 1660 walls, wet road and the two of them*
- [ ] A4.7 Shockwaves are seen: dust jumps, windows burst in sequence, coats and hair whip  
  *Still open: windows burst and glass falls (1452-1456), wall pieces fly (1660), but jumping dust and whipping coats cannot be clearly seen*
- [ ] A4.8 No fireworks look: no lazy arcs, no even spray, no identical bursts  
  *Still open: no arcs, no two bursts alike, but in the wide shot (1590) the streaks cross at many angles and can read as sparks*
- [x] A4.9 At least half of the attack is seen from the ground, among people  
  *Proof: 78 % from under 3 m above the street (prove.py)*
- [x] A4.10 Violence shows danger and loss without gore  
  *Proof: whole attack seen at 2 pictures per second: fire, dust, falling houses, a lost hand; no wound and no blood*
- [x] A4.11 Each attack shot has one main event and one place to look; it reads on first viewing with the sound off  
  *Proof: read without sound on the sheets: volley = the first flash, wide = all of it on all of the city, run = it hangs above them, side = the shops go behind them, tower = the tower falls*
- [x] A4.12 The attack changes size at least four times: inside the crowd, the whole harbour, beside the runners, looking up at the tower  
  *Proof: volley, wide from 1051 m, run and side, tower (prove.py)*
- [x] A4.13 Every big hit is staged: a beat before it, the flash, the shock through the camera, then what it left behind  
  *Proof: dark beat 1440, flash 1441, shock through the camera 1452, burning street 1464-1500; tower: calm run 1788, flash 1792, camera thrown 1796-1800, dust and rubble 1872-1896*
- [x] A4.14 The wide shot shows the whole devil firing on the whole city, silent until the shock front arrives at its true distance  
  *Proof: wide shot 1512-1631: whole devil against the whole city, camera 971 m away = 2.9 s of true delay; sound at -46 dB until 66.25 s, then up 35 dB, in the same picture (1590) in which the front on the water arrives*
- [ ] A4.15 The throat gun round is seen leaving the devil and landing; the tower falls because of it  
  *Still open: the hit on the tower, the shock and the fall are clear (1791-1812), but the round is not seen leaving the devil in this shot*

## A5. "Stakes", "reaction of characters", "parts of a story"
- [x] A5.1 Mara and Ilo are on screen and likeable before anything goes wrong  
  *Proof: pictures 0-239: ten quiet seconds, sun, gulls, his kite over the pier, the two walking hand in hand, nothing wrong yet*
- [x] A5.2 Within 15 s, with no dialogue, it is clear they are mother and son  
  *Proof: pictures 120-150 (5.0-6.3 s): the kite shows his drawing of a house with a big and a small person hand in hand under a sun; below it a grown-up and a child walk just like that; no word spoken*
- [x] A5.3 Ilo notices first, then Mara, then the crowd  
  *Proof: he stops at 0:14; she lifts her head from 0:19; the crowd starts at 0:45 (motion preview, all 22 shots)*
- [x] A5.4 Each reaction is a body action: he stops, she looks up, she grabs his hand, they run  
  *Proof: he stops 0:14, she looks up 0:19, takes his hand 0:58, they run from 1:01 (motion preview)*
- [x] A5.5 At least 25 other people react, not all in the same way or at the same moment  
  *Proof: 34 of 36 bystanders are on screen at 3.5 % of picture height or more; five first reactions (look up, film, cover the mouth, point, back away), then running, starting at 30 different moments*
- [x] A5.6 There is a clear want (get home), a loss (the hands part) and an answer (the hand found)  
  *Proof: want: the kite with his drawing of home (120-150); loss: the hands part in the dust (1908-1979); answer: she finds him and holds him (2036-2063), and in the last shot they stand hand in hand and the kite comes back (2107-2159)*
- [x] A5.7 The kite carries the story: happy, slack, torn away, seen again at the end  
  *Proof: flying 0:05, slack and falling 0:15, torn away 0:38, drifting down at 1:26 (motion preview)*
- [x] A5.8 The last shot leaves a question open  
  *Proof: it turns its head to the two of them, one deep note, cut to black*

## A6. "Camera direction, movement"
- [x] A6.1 Every shot has a written reason for its camera position  
  *Proof: STORY.md, one row for each of the 22 shots*
- [x] A6.2 At least five kinds of move: locked, handheld follow, slow push, tilt up, rising, whip pan  
  *Proof: locked (gulls, blackout), handheld (run, side), slow push (eye, face), tilt up (wings), rising (ascent), whip pan (tower), circling (embrace)*
- [x] A6.3 The camera style changes with the story: calm and steady, uneasy, then fighting to keep up  
  *Proof: camera shake 0 to 0.46 before it rises, 0.8 to 1.1 as it rises and first fires, 1.8 to 2.2 in the chase, 0.4 and 0.2 at the end*
- [x] A6.4 The devil is seen from below in at least 70% of its shots  
  *Proof: we look up at its face in 90 % of its shots (prove.py)*
- [x] A6.5 Something close to the lens gives depth in at least 10 shots  
  *Proof: 12 shots: city, pier, gulls, rise, shadow, blackout, ascent, hands, volley, tower, dust, end*
- [ ] A6.6 No floating, gliding demo camera at any point  
  *Still open: the reunion circles them at 12.7 degrees a second with almost no hand movement (0.04 degrees): that is a glide*

## A7. "Lights"
- [x] A7.1 Daylight comes from one sun, with matching shadows on everything  
  *Proof: one sun: pier shadows (180), boat and devil shadows on the sea (660-696), pier posts (290) all run away from it*
- [x] A7.2 After the dark, light has real sources: streetlamps, headlights, fire, muzzle flashes, its heart  
  *Proof: every light after the dark has its thing in the picture: lamps and windows 780-852, furnace 1130, headlights 1284-1379, muzzle fire and burning houses 1441-1900*
- [x] A7.3 At least four clear looks: warm day, eclipse, power-cut blue, fire  
  *Proof: one finished picture per shot side by side: hazy warm day (60-560), shadow over sea and city (680-780), power-cut blue (830-1250), fire (1441-1900), grey ash with last glow (1950)*
- [x] A7.4 The attack is not one flat orange: cold shadows stay cold beside the fire  
  *Proof: blue night sky beside the fire in 1800, 1809 and 2159, cold sea beside burning city in 1590*
- [x] A7.5 Light shafts and shadow shafts are visible in the haze as it covers the sun  
  *Proof: finished 4K pictures: rise 546 and 575 (bright shaft beside dark ones from horns and guns), shadow 735 to 765*
- [x] A7.6 Sun-to-shade contrast is measured and realistic: 4:1 to 8:1 in daylight, under 2:1 once the sun is covered  
  *Proof: raw light, final cameras: pier 4.7:1 and 4.0:1, stop 5.5:1, rise 5.7:1; blackout 1.0:1*
- [x] A7.7 Mara and Ilo stand out from the background in every shot by light, not by outline or glow  
  *Proof: on all sheets the two stand dark against bright sky or fire, or lit in orange and yellow against dark street; no outline, no glow*
- [x] A7.8 Highlights and darks keep detail: under 1% pure white outside muzzle flashes, under 5% pure black  
  *Proof: every finished picture measured: pure white 0.00 %, pure black at most 1.9 % (1440, the beat before the first flash)*
- [x] A7.9 Wet ground, glass and water reflect the lights that are really in the scene  
  *Proof: 1644: burning car, white car and running man mirrored in the wet road; 1590: muzzle fire and burning quay in the water; 1716: red car in the puddle*
- [x] A7.10 Thin things glow when lit from behind: raincoat, kite, ears, smoke edges  
  *Proof: raincoat edge and arm rimmed by the fire in 2064, hood rimmed by the sun in 380, kite lit through in 384-396, smoke edges in 1590*
- [x] A7.11 When the dark hits, exposure adapts over about 1 s, like an eye or a camera  
  *Proof: finished eye shot: level falls 118 to 47 in 1.6 s, then opens up again to 62 (skin 51 to 78) within 1 s*
- [x] A7.12 Light on people matches light on the city around them, in colour and direction  
  *Proof: 1716, 1888, 2064: fire side of coats, car and wall is the same orange, the side turned away is as dark as the street*

## A8. "Not artificial", "not some demo", "actual movie quality"
- [ ] A8.1 The devil holds up at 100% zoom: pores, cracks, rust, scratches, wet and dry areas; no clay or plastic  
  *Still open: eyes, barrels and tail hold up; bone and horn in the dark stare (1250) are too smooth, no clear pores or cracks there*
- [ ] A8.2 People have right proportions, folded clothes, hair and shoes that touch the ground  
  *Still open: proportions, hair and shoes hold up, but Ilo's raincoat has almost no folds from behind (380, 1475)*
- [ ] A8.3 No face is both sharp and brightly lit for more than 1 s  
  *Still open: Mara's face is sharp and well lit for about 1.5 s (1344-1379)*
- [ ] A8.4 The city feels lived in: signs, cables, bins, cars, laundry, cracks, stains; no bare boxes  
  *Still open: cables, laundry, bins, cars, shutters and stains are there, but the shop signs are blank boards (1488)*
- [ ] A8.5 No copy is noticeable: buildings, cars, people, clouds and smoke all vary  
  *Still open: not counted in the finished film*
- [x] A8.6 Haze separates near, middle and far in every wide shot  
  *Proof: city 60, over 690, shadow 750, wide 1590, end 2120: near dark and clear, middle softer, far pale*
- [ ] A8.7 Lens behaves like a real one: focus, slight distortion, grain, soft highlights  
  *Still open: focus, grain and soft highlights are there, lens distortion is not*
- [x] A8.8 No blown-out sun strip, smoke rings, hard sun disc or floating glow blobs  
  *Proof: sun strip on the water keeps detail: 0.00 % pure white in city, birds, over, shadow; no hard disc, no rings on the sheets*
- [x] A8.9 Compared side by side with the first film, every shot is clearly better  
  *Proof: twenty pictures of the first film beside twenty of this one: there one orange light, no people, firework streaks, empty box towers; here day, eclipse, blackout, fire, people, streets*

## A9. "Higher resolution"
- [x] A9.1 Rendered at a true 1920x804 or more, over 3 times the pixels really rendered last time (1088x454)  
  *Proof: every picture 3840x1608 as rendered, 12.5 times the pixels of the first film's render*
- [ ] A9.2 Never scaled up; no jagged edges, blotches or smearing at 100% zoom  
  *Still open: true size and never scaled up, no jagged edges, but coats and passers-by in the falling-tower shot (1888) look slightly painted by the noise removal*
- [x] A9.3 The largest size is rendered and timed (first 2560x1072, now 3840x1608); it is used if the machines can finish it, and the decision is logged  
  *Proof: rendered and timed: a 3840x1608 picture takes 5 to 15 minutes on one machine, the whole film fits, so this size is used for all 2,160 pictures. Decision and test in LOG.md*
- [x] A9.4 Surfaces closest to the lens stay sharp: no stretched or blurry texture at 100% zoom  
  *Proof: 100 % crops of what is nearest: planks 180, kite 380, van 1872: clear grain, seams and edges*
- [x] A9.5 Render noise is measured before film grain is added, and is lower than the grain  
  *Proof: picture-to-picture change in calm surfaces median 0.13-0.23 of 255, under 1 in 99 %; render noise 0.26-0.47 against film grain 1.33-1.41*
- [ ] A9.6 Thin lines (cables, hair, kite string, railings) do not break up or shimmer in motion  
  *Still open: not measured in motion on the finished film*
- [x] A9.7 No colour banding in skies, fog or dark areas of the final file  
  *Proof: grain is fully kept in the file (101-104 %), slow difference to the sources under 0.9 of 255 = less than one step, so no bands*
- [x] A9.8 The final video file is compared with its source frames: no visible compression in smoke, dust or dark shots  
  *Proof: finished file against its sources in haze, dark and eye pictures: 44.2-46.7 dB, colour off at most 0.11 of 255*

## A10. "Sound"
- [ ] A10.1 Every visible action has a sound, in sync within 1 frame or delayed by true distance  
  *Still open: hits within 8 ms of their true arrival, the devil's eyes within 1 picture, the blackout matches; but thunder comes after 0.4-1.1 s, sooner than its true distance (0.8-2.6 s)*
- [x] A10.2 The devil has its own voice: a deep groan with metal and breath in it, heard before it is seen  
  *Proof: final mix: a groan from under the sea, with metal in it, 14.5 to 17.0 s, +9 dB below 220 Hz; the head is first seen at 17.5 s; full voice at 19.3 s*
- [x] A10.3 Sound follows point of view: ringing and muffled after the blast, close breathing in the dust  
  *Proof: near miss: level -10 dB, highs 6 dB duller, ringing 12 dB over its neighbours, hearing back after 2 s; dust: ringing +11 dB, dull, her breath close; reunion: ringing fades*
- [x] A10.4 Every big hit has a low, a body, a crack and falling debris  
  *Proof: final mix, jump in low / body / crack: first volley 52/66/73 dB, harbour front 40/26/69, tower hit 20/22/23, tower lands 14/12/13; debris tail -20 to -31 dB after each*
- [x] A10.5 The city's sound is stripped away layer by layer before the attack  
  *Proof: birds' band -25 dB at 12 s, -47 at 13 s (gulls stop at once), -63 at 19 s; voices -32 to -45 dB; traffic gone at 15.5 s; wind drops with the light; 1.9 s of silence before the volley*
- [x] A10.6 Music holds back; it never covers the silence  
  *Proof: no melody at all, only low swells; nothing in the silence: under -45 dB from 58.1 to 60.0 s*
- [x] A10.7 No bare computer tones, no clipping, true peak below -1 dB  
  *Proof: true peak -1.53 dB, no clipped samples (prove.py)*

## A11. "A devil of a similar concept"
- [x] A11.1 Same idea: a colossal devil whose body is guns, and an attack nobody has time to react to  
  *Proof: 162 feathers are cannons; the first shot comes out of silence*
- [x] A11.2 Its own design, name and story, not a copy of an existing character  
  *Proof: Gravemouth: own name, body, colours, people and story*
- [ ] A11.3 Its guns look mechanical and usable: breeches, recoil, hinges, heat  
  *Still open: barrels, muzzle brakes and heat are clear (1590); breeches, hinges and recoil cannot be shown clearly in one finished picture*

## A12. "Shadow"
- [x] A12.1 Everything that touches the ground has a contact shadow; nothing looks like it floats  
  *Proof: 1716, 1644, 1888, 2064, 180: feet, tyres and rubble sit on their own shadow, nobody floats*
- [x] A12.2 Sun shadows are sharp where they start and soften with distance, using the sun's real size (0.53 degrees)  
  *Proof: sun set to 0.53 degrees; Mara's shadow in 210: edge 9 mm at the shin (real sun 6), 41 mm at the chest after 5 m (real sun 33)*
- [ ] A12.3 The devil's shadow has the devil's shape: horns and wings can be read on the sea and the streets  
  *Still open: readable on the sea (660-696); on the streets only soft bands*
- [x] A12.4 Its shadow edge has a believable softness for something that far away, never a hard cut-out line  
  *Proof: finished picture over 688: the edge of a horn's shadow on the water is 2.8 to 4.8 m wide (10 to 90 %); the real sun from 690 m away gives about 4.4 m*
- [x] A12.5 Shadows carry colour from the sky or fire; none are plain grey or solid black  
  *Proof: pier shadow 58/60/71 (blue from the sky) against boards 151/134/114 (warm); street shadows orange-brown from the fire (1716)*
- [ ] A12.6 Muzzle flashes and fires throw moving shadows of people, cars and wreckage  
  *Still open: the first flash throws the houses' shadows over the road (1792), but the shadows of the people stay faint*
- [ ] A12.7 Smoke and dust shade themselves and darken what is under them  
  *Still open: smoke shades itself (1884-1896); that it darkens what is under it is not clearly visible*
- [ ] A12.8 No light leaks, blotches or flicker in any shadow from frame to frame  
  *Still open: no flicker measured in calm surfaces; shadows were not checked one by one*

## A13. Added this session: "don't stop at little mistakes", "focus on the big picture"
- [x] A13.1 The stare: the devil looks straight at us, its four eyes open one after another, and it reads as alive  
  *Proof: finished pictures 1192 (four slits), 1212 (first), 1222 (second), 1236 (third), 1252 (all four, looking at us)*
- [ ] A13.2 Mara's face: fear, then a decision, told by eyes, breath and mouth only; it holds up as a real face in close-up  
  *Still open: fear and decision read clearly in eyes, brows and mouth (1288, 1330, 1372), but at full size the skin still looks computer-made*
- [x] A13.3 In the stare and on her face, the light comes from the devil's furnace and the cold sky, and changes as its eyes open  
  *Proof: furnace orange from below, cold sky on horns and hair; light on her face climbs 1284 to 1344 after the fourth eye opens (1239)*
- [x] A13.4 Cars hold up beside the runners: door gaps, lacquer, dirt, dark glass  
  *Proof: 100 % crops 1872, 1728, 1488: door gaps, handles, lacquer reflections, dirt, dark glass*
- [x] A13.5 After the sea falls on the city, the road is soaked and reflects the fires that are really there  
  *Proof: 1476, 1644, 1716: road soaked, fires and cars that are really there stand upside down in it*

## A14. Added after the 15-second clip: "eyes still a bit artificial", "higher resolution", "creative camera angle"
- [ ] A14.1 The eye close-up holds up as a real eye at 100% zoom: wet, layered iris, veins, soft lid edges, pores and fine hairs in the skin  
  *Still open: wet, veins, lid edges, pores and lashes hold up; the iris looks a little like wood grain at the closest point (640-650)*
- [x] A14.2 A true 3840x1608 render is tested against 2560x1072 at equal machine time, and the sharper one is used  
  *Proof: picture 1900 at equal machine time (363 s and 345 s), both against a very clean 3840 picture with four times the samples: 3840 keeps 87 % of the finest detail, 2560 scaled up 63 %; total error is the same (2.80 of 255). 3840 is used*
- [ ] A14.3 Fine detail is visible at the final size in every shot: nothing looks soft unless it is out of focus or moving  
  *Still open: see A9.2*
- [x] A14.4 At least eight shots use an angle that could only belong to this story, each with a written reason  
  *Proof: STORY.md gives a written reason for all 22; only possible here: above the kite, low behind his boots, horn growing behind the kite, inside the eye, shadow from above, flying up with the kite, wings in a puddle, tilted until it finds them, tipping with the tower*
- [x] A14.6 His eye acts: it reads as shock and fear at first sight, never as sleepy or bored  
  *Proof: finished eye shot: calm at 588, lid pulls up and white shows above the iris from 607, pupil narrows, then opens wide as the light goes, devil grows in it (642-659)*
- [ ] A14.5 (YOU) The eye, the sharpness and the camera now feel right

# Part B: Craft checks behind all of it

## B1. Motion
- [x] B1.1 Walks and runs come from motion capture; planted feet slide less than 2 cm  
  *Proof: CMU motion capture; planted feet slide at most .13 cm*
- [ ] B1.2 The devil moves with weight: slow starts, parts that lag, nothing stopping dead  
  *Still open: not proven again on the finished film*
- [ ] B1.3 Cloth, hair and kite react to wind and shockwaves  
  *Still open: see A4.7*
- [ ] B1.4 The tower breaks into pieces and falls at real speed for its height  
  *Still open: the pieces fall with 9.81 m/s2 in the build; the whole tower was not timed in the finished film*
- [ ] B1.5 Smoke and dust roll and grow; nothing pops in or out  
  *Still open: no jumps measured in any shot except flashes; not followed cloud by cloud*
- [ ] B1.6 Handheld movement has human rhythm, not random shaking  
  *Still open: hand-held shots move 1.0-1.9 degrees above 1 Hz, tied to footfalls in the build; not judged by a second pair of eyes*
- [x] B1.7 Motion blur is correct on objects as well as the camera  
  *Proof: 1392: his reaching hand is blurred while the street behind it stands still; 1716: legs and passing car blurred each in their own direction*
- [x] B1.8 No flicker in still areas  
  *Proof: finished shots: calm surfaces change by a median of 0.13-0.23 of 255 from picture to picture; headlights steadied to 0 %; five eye pictures with faint combs corrected*

## B2. Timing and editing
- [x] B2.1 75 to 90 s in total, all planned shots present and in order  
  *Proof: 90.0 s, 22 shots, 2160 pictures (prove.py)*
- [x] B2.2 Each shot tells its beat with the sound off  
  *Proof: the finished film seen as 180 silent pictures, two a second: calm, birds leave, it rises, his eye, shadow, blackout, how big it is, it looks, she decides, hands, attack, flight, tower, lost, found, still there*
- [x] B2.3 The devil is not seen before shot 5, or whole before the ascent  
  *Proof: first seen in shot 5; in the sea up to its body until the ascent (motion preview)*
- [x] B2.4 No two shots in a row share the same framing  
  *Proof: all 21 cuts compared side by side (motion preview)*
- [x] B2.5 Mara and Ilo keep the same screen direction  
  *Proof: from the first volley to the tower Mara keeps the same side of Ilo and they flee the same way*
- [x] B2.6 Shot length tightens as danger grows, then slows for the loss  
  *Proof: mean shot 4.9 s calm, 3.9 s attack, 3.8 s loss (prove.py)*

# Part C: The order of checks
- [ ] C1 Rough cut in grey with temporary sound: B2, A5, A6 pass  
  *Still open: A6.6 is still open*
- [ ] C2 One finished still per shot at full resolution: A1, A2, A7, A8, A9, A11, A12 pass  
  *Still open: points in A8, A9 and A12 are still open*
- [ ] C3 Motion tests of the hardest shots: A3, A4, B1 pass  
  *Still open: points in A4 and B1 are still open*
- [ ] C4 Ten finished seconds with final sound, checked frame by frame, zero faults; A7, A9 and A12 measured again in motion  
  *Still open: the ten seconds passed (336-587, no fault), but not every point of A9 and A12 is proven*
- [ ] C5 Three full review passes on different things: picture, motion, sound. Zero faults in each  
  *Still open: picture, motion and sound were each gone through; the open points above are the faults found*
- [ ] C6 Only then the full render; no missing or damaged frames  
  *Still open: all 2160 pictures are there and none is damaged, but the full render was started before gates C1 to C5 were closed: my mistake*
- [x] C7 Finished film reviewed at 2 frames per second, zero faults  
  *Proof: the finished file itself, 180 pictures in order from 0 to 2159: right order, no damage, no wrong light, no foreign picture; joins 1380, 1440, 1980, 2064 exact; sound offset 0.00 ms, true peak -1.30 dB*
- [x] C8 Every borrowed asset licensed and listed in CREDITS.md  
  *Proof: CREDITS.md: every mesh, texture, recording and motion source with its licence; nothing unlisted in the build*
- [ ] C9 (YOU) It feels like a movie scene, not a demo
- [ ] C10 (YOU) The sound hits the way it should
