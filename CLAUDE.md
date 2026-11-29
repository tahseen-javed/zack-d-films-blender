# CLAUDE.md — 3D Blender Videos

Project memory for this repo. Read fully before every build.

## PRECEDENCE NOTE (added 2026-11-28, assumption stated per Section 0)
The user's earlier permanent decisions stay in force wherever the master prompt below differs, until the user changes them:
1. **Where it renders:** GitHub Actions (laptop 0 load, C: 0%). Not local. Render profile = `quality` (Cycles CPU, every frame rendered by Blender at true 60 fps, 32 spp), not the EEVEE / 30 fps / 48-sample / local-render line in Section 8.
2. **Length:** default 20–35 s (user rule). Use a longer video (up to 60 s) only when the user's script is that long.
3. **Assets:** CC0 only (Poly Haven materials/HDRIs; CC0 characters from MakeHuman, Quaternius, Kenney, Poly Pizza CC0). No CC-BY or Sketchfab non-CC0 unless the user says so (Tier A in Section 6 is limited to CC0).
4. **Assembly:** every pixel is a Blender render; parallel chunks are joined and mixed with FFmpeg in Actions (`produce.yml`). The Blender-VSE-final-render line in Section 8 is not implemented; captions and stopper text are still Blender text objects.
5. **Before each video:** state the estimated time and the token budget (100k–200k, hard max 200k) in one line, then continue without asking. Final files go to `C:\Users\Hp Pro Book\Documents\Dush Fable 3D Blender videos`.
6. **Voice:** Kokoro `am_fenrir` at speed 0.94, American English, energetic (permanent from 2026-11-29). It replaces `am_michael` (Videos 01 v1/v2) because the voicetest showed it is the closest match to the 12 reference shorts: pitch range 11.7 semitones vs 8.1 for michael (reference 14.6). Keep it the same in every video.
7. **Section 14 (added 2026-11-29, end of this file) wins over items 1-2 above where they differ:** 30 fps always (never 60); 45-60 s format (a shorter script is built as-is and reported as "script too short for this format"); EEVEE look rules; MPFB humans; every shot moves. Renders still run on GitHub Actions.
See also SKILL.md and STYLE.md in this repo.

---

# POV INTERACTIVE DEDUCTION SHORTS — VIDEO ENGINE MASTER PROMPT v1
(One finished video per script. Read it fully before every build.)

## SECTION 0 - MISSION AND ASSUMPTIONS
Build vertical YouTube Shorts of the exact type described in Section 1, one finished MP4 per script, fully automatic, for a USA audience in American English.
Toolchain (all free): Claude Code in VS Code controls Blender through the Blender MCP. BLENDER ONLY: every visual frame of every video is modeled, animated, edited and rendered inside Blender (EEVEE). Kokoro TTS (the permanent channel voice) makes the narration, faster-whisper gives word timing, and ffmpeg is used only for audio mastering and the final file check. Full rule in Section 8.
Talk to me in Roman Urdu, short and direct. Never ask permission. State any assumption in one line and continue.

## SECTION 1 - WHAT THIS VIDEO TYPE IS (reference sample, analyzed frame by frame)
NAME: POV Interactive Deduction Short. About 60 seconds, 1080x1920, about 30 fps, stylized-realistic 3D.
CONCEPT: the viewer IS the protagonist. Narration is second person ("You're a detective... You inspect... Your stomach drops"). One location, one puzzle, solved clue by clue, ending on a twist that recontextualizes the opening.
REFERENCE STORY: you arrive at a murder scene; a dog growls and blocks you (obstacle); there are no signs of forced entry (clue 1); the neighbor says the dog did not bark last night, so the killer was someone it knew (clue 2); the victim's phone shows an ex with 4,000 missed calls (clue 3); your partner walks in, his face matches the photo, and the dog does NOT bark at him (reveal and kicker).
REFERENCE BEAT SHEET (approximate seconds):
0-1.4 glowing green detective badge in a first-person hand | 1.4-2.2 hand on the door lock | 2.2-3.4 door opens, victim in red glow, dog blurs past | 3.4-4.6 top-down floor plan on a flat cyan backdrop with green and red outlines | 4.6-12 dog snarls and lunges at the lens, owner strains on a neon-green leash | 12-16 you finally enter, macro of red glowing scratches on the neck | 16-22 door and lock macro, "no forced entry" | 22-27 ghost silhouette holding a key under a glowing question mark | 27-33 dog in red glow, neighbor drinks coffee, crossed-out sound icon, green and red laser line across a top-down room | 33-48 phone sequence: partner texts, victim's lock screen, fictional dating app, "It's over", floating chat bubbles, 4,000 missed calls, photo of his face | 48-54 your stomach drops, you hear the door open behind you, partner walks in | 54-60 he did not sleep last night, and the dog does not bark.
LOOK: glossy PBR game-cinematic 3D, deep blue and violet ambient light with warm amber practical lamps, shallow depth of field, soft bloom, realistic materials (marble, wood, tile, fabric).
CAMERA: first-person hands holding props; macro inserts (eye, teeth, wound lines, lock); top-down floor plans; low-angle hero shots with characters leaning into the lens; over-the-shoulder; phone-screen takeovers; whip pans and crash zooms. A new framing every 1 to 2 seconds, mostly continuous camera moves and morph transitions, with very few hard cuts.
BAKED ANNOTATIONS (in-world, shapes only): neon green glow = look here, clue, safe. Neon red glow = danger, victim, impact, wound. Neon question mark over anything unknown. Red crossed-out icon for an absence (no sound). Translucent ghost silhouette for what might have happened. Vertical green and red laser line for time or before and after. Glowing outlines on props and floor plans.
CAPTIONS: white bold sans, bottom third, 2 to 4 words at a time, synced to the voice, present from frame 1.
AUDIO: one continuous second-person narrator with no dead air, mastered loud (mean about -14 dB, peaks near 0 dB), plus whooshes, hits and a low tension bed.
STORY SHAPE (60 s): Hook 0-4 | Obstacle 4-12 | Clue 1 12-24 | Clue 2 24-32 | Clue 3 32-48 | Reveal 48-54 | Kicker 54-60.

## SECTION 2 - SCENARIO LIBRARY (the grammar is the same, the story changes every time)
Rotate: crime or detective logic; history POV (you are the guard, sailor, inventor or clerk at a real event and one clue exposes the myth); survival decision (three items, one choice); heist or escape-room logic; science or engineering mystery; courtroom evidence; time-traveler trap; haunted-house rational explanation. Each video has ONE scenario, ONE location, ONE hero prop and ONE reveal that makes the viewer replay.

## SECTION 3 - THE 4-SECOND HOOK (highest priority in every video)
Goal: the viewer must freeze within 4 seconds. The hook is VISUAL first and verbal second.
FORMULA: ROLE + CRISIS + GLOWING PROP + REVEAL. Inside 0 to 4 seconds the video must deliver:
(a) 0.0-0.6 s: a motion event and a glowing annotation already on screen. No black frame, no logo, no fade-in.
(b) 0.6-2.0 s: the viewer's role is stated and a first-person hand shows the role prop (badge, key, map, ticket, lantern).
(c) 2.0-3.4 s: the crisis is revealed by a physical action (door opens, floor drops, lid lifts) with a red or green glow reveal.
(d) 3.4-4.0 s: the first obstacle or impossible detail appears (growling dog, ticking clock, missing object, something enormous).
NARRATION: the first spoken line is 12 words or fewer, second person, and starts at exactly 0.0 s. Banned openers: greetings, "did you know", "in this video", channel names.
HOOK TYPES (rotate, never the same type twice in a row):
1. Role + Crisis: "You're a night guard and the vault door is open."
2. Impossible scale: a giant object blocks a normal street, the camera tilts up to show it.
3. Countdown: a glowing timer starts at 10 seconds while the situation escalates.
4. Contradiction: the evidence on screen says the opposite of what the first line claims.
5. Forbidden macro: one tiny detail fills the screen, then the camera pulls back to the whole scene.
6. Reversal: open on the final result, then rewind with a laser line to the start.
RULES: at least 3 different framings inside 4 s; one macro or extreme close-up inside 4 s; spend the best image of the whole video here. STOPPER TEXT: 3 to 6 words, top third of the frame, shown 0 to 4 s, bold with a neon edge, separate from the captions and adding new information (example: THE DOG KNOWS THE KILLER). HOOK QC: extract frames at 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5 and 4.0 s, check conditions (a) to (d), and rebuild the hook until all four pass.

## SECTION 4 - RETENTION MECHANICS AFTER THE HOOK
- A pattern interrupt (new set piece, new location angle or new annotation type) at least every 5 to 6 seconds.
- An open loop every beat: each clue ends with a "but" or a question that the next clue answers.
- A mini-reveal around every 10 seconds, the big reveal at 80 percent of the runtime, a one-line kicker that flips the opening.
- Mute-readable: the story must be understandable from images, annotations and captions alone.
- The last frame rhymes with the first (same prop, same camera height or same glow) so the Short replays seamlessly. The final line of the script calls back to the opening line.

## SECTION 5 - VARIETY ENGINE (every video must be different and eye-catching)
Keep variety_log.md in the project root and read it before planning. For each new video choose and log: scenario type, hook type, location, time of day, palette, key-light setup, hero prop, cast (names, outfits, hair, skin tones), signature camera move, signature set piece, transition set. No value may repeat from the last 10 videos; locations and palettes may not repeat from the last 15.
PALETTE BANK (rotate): COLD NOIR (blue and violet with amber lamps; used by the sample, so reserve it) | SUNSET BRASS (orange and teal) | NEON ARCADE (magenta and cyan) | FOG GREEN (desaturated green-grey) | SNOW WHITE (ice blue and white) | CANDLE CRYPT (warm black and orange) | DESERT NOON (sand and sky) | TOXIC LAB (teal and yellow) | ROYAL RED (burgundy and gold) | STORM GREY (steel and rain).
SET-PIECE MENU (use at least 3 per video, different every time): top-down blueprint morph | X-ray or ghost silhouette | time-scrub rewind on a green and red laser line | tilt-shift diorama pull-back | split-screen before and after | giant-prop scale reveal | slow-motion macro impact | phone-screen takeover with fictional UI | evidence board with red string | floating shape labels | keyhole fly-through | floor cutaway cross-section.
Never reuse a face, outfit or room layout from the log. Build a new location kit when needed.

## SECTION 6 - CHARACTERS AND QUALITY TIERS
Characters are diverse adults with expressive faces. They NEVER talk on screen (no lip-sync); they only emote and gesture. The narrator is the only voice. No real people, no real brands or logos; use fictional app names and generic props. Each recurring person is built once (front, side, close-up reference) and reused so the look never drifts.
QUALITY LADDER (pick the highest tier reachable inside the render budget, state the tier in one line, never go below Tier C):
- Tier A: sample-like realistic stylized humans, only with free license-clean assets (CC0 or CC-BY from Poly Haven, Poly Pizza or Sketchfab through the Blender MCP integrations when keys exist). Log every license in credits.md.
- Tier B: semi-stylized 3D mannequin people built in Blender (smooth heads, clothes, hair cards, big readable eyes) with realistic lighting and materials.
- Tier C: cute chibi 3D characters and props with the same lighting, palette and annotations.
DARK TOPICS: no blood, no gore, no weapon use. Victims are a glowing outline or a sleeping-pose figure. Keep everything advertiser-friendly.

## SECTION 7 - SCRIPT TO SHOT PLAN (automatic, no approval)
Input: SCRIPT N as plain narration, second person preferred. Never change my words. If the first line fails the hook rules, keep the words and fix the hook with visuals and stopper text.
Order: generate the narration first (Section 9), get word timestamps, then plan to the real timings. Shots are 1.0 to 2.0 s each (about 30 to 45 shots for 60 s). Write plan.md as a compact table: shot no. | time | size and angle | subject and action | annotation | set piece | assets.
Every clue appears as a prop or an action, not only in words. The annotation grammar in Section 1 is mandatory. No words inside the image except captions, stopper text and fictional phone UI.

## SECTION 8 - BLENDER ONLY: BUILD, EDIT AND RENDER (Blender through MCP)
BLENDER-ONLY RULE (non-negotiable):
- Every visual is made in Blender: characters, props, rooms, lighting, camera moves, glow annotations, question marks, laser lines, ghost silhouettes, phone screens, floor plans, transitions, stopper text and captions.
- Banned for visuals: three.js, HTML or CSS, canvas, Remotion, Python image drawing (PIL or OpenCV), stock footage, screen recordings and AI image or video generators. If something seems easier outside Blender, still build it in Blender.
- Final assembly happens in the Blender Video Sequence Editor: shot clips, narration, SFX, captions and stopper text go on VSE channels, and Blender renders the final MP4 (H.264 video, AAC audio).
- Allowed outside Blender, for audio and checks only: Kokoro TTS, faster-whisper, Python sound synthesis, ffmpeg loudnorm on the audio mix before import, ffprobe and frame extraction for QC.
- Assets from free libraries (Poly Haven, Poly Pizza, Sketchfab) are fine only when imported into Blender and rendered there.
- One folder per video: scripts/, plan.md, shots/, audio/, captions/, final/. Save the .blend before every MCP code execution (the MCP can run arbitrary Python).
- Build a reusable KIT once in kit/: materials (marble, wood, tile, fabric, glossy plastic), lighting rigs per palette, green and red emission glow materials, camera rigs (first-person hands, macro, top-down, low-angle hero), annotation helpers (outline glow, question mark, crossed icon, laser line, ghost shader), phone-screen builder (Blender text objects and shapes), transition helpers. Reuse it; never rebuild per video.
- Render with EEVEE at 1080x1920, 30 fps, bloom on, motion blur on for whips, about 48 samples, AgX view transform, light denoise. First run a 3-frame benchmark and a 480x854 draft pass of every shot, review a contact sheet, then final-render only approved shots.
- If the estimated final render exceeds 90 minutes on this PC, write render.sh and a GitHub Actions workflow so shots render in parallel on free runners, or prepare the .blend for SheepIt. Otherwise render locally. Render each shot to its own clip so one failed shot never forces a full re-render.
- TOKEN BUDGET: under 200,000 tokens per video. Reuse the kit, batch MCP calls, never print long logs, never re-read big files.

## SECTION 9 - VOICE, CAPTIONS, SOUND, EDIT
- Voice: Kokoro TTS, the permanent channel voice, never changed. Second-person narrator, confident, tense, quick pace of about 2.5 words per second (60 s is about 140 to 150 words). Generate the whole script as ONE continuous take, no silence over 0.4 s, no leading silence.
- Run faster-whisper on the narration for word timestamps (words.json) and drive every shot and caption from it.
- Captions: Blender VSE text strips (or text objects parented to the camera), timed from words.json by a Python script run through the MCP; 2 to 4 words per caption; white bold sans (Montserrat ExtraBold or Arial Black), black outline, soft shadow; centered at 68 to 74 percent of the frame height, clear of the platform UI; optional green for clue words and red for danger words.
- SFX (synthesized with Python and numpy, or free CC0): whoosh on every whip, low hit on every reveal, riser before the big reveal, heartbeat or ticking under tension, phone buzz, door creak. Duck SFX 6 dB under the voice. Dark ambient bed at about -26 dB.
- Master: loudnorm I=-14 LUFS, true peak -1.0 dB, no clipping.
- Edit grammar: punch zoom 1.00 to 1.08 over 0.4 s on 4 to 6 key words; 0.3 s screen shake on impacts and reveals. Animate both in Blender (camera keyframes or VSE transform strips), never in ffmpeg.

## SECTION 10 - QC GATES (fix, then re-check)
- [ ] 1080x1920, about 30 fps, duration 45 to 60 s, never over 60 s.
- [ ] Every visual frame was made and rendered in Blender; the final MP4 came out of the Blender VSE.
- [ ] Hook passes the Section 3 frame check and the stopper text shows 0 to 4 s.
- [ ] A contact sheet at 1 frame per second shows a new framing every 1 to 2 s and no repeated shot.
- [ ] Every clue is visible as a prop or action; green means clue, red means danger; no stray words.
- [ ] No black frames, voice starts at 0.0 s, captions synced within 0.15 s, no dead air.
- [ ] variety_log.md and credits.md updated and compared with earlier videos.
- [ ] Loop check: last frame rhymes with the first.
- [ ] File saved as final/NN - Script N - short title.mp4.

## SECTION 11 - OUTPUT TO ME
After each video, in Roman Urdu: file path, duration, tier used, hook type, palette, and any limitation, one line each. No recap of the steps.

## SECTION 12 - HARD RULES
1. Never ask permission; decide and report in one line.
2. Every script listed below is a video to build, in order, without stopping between them.
3. The first 4 seconds are the priority; never trade the hook for polish elsewhere.
4. Every video must differ from the last 10 in location, palette, cast and set pieces.
5. Free tools only.
6. No real brands, logos, celebrities or private individuals; fictional names only.
7. No gore, no on-screen violence, no real tragedies.
8. Characters never talk; one narrator voice only.
9. Never expose internal steps in chat.
10. If something still fails after 3 retries, deliver the best version and state the issue.
11. BLENDER ONLY: every video is built and rendered in Blender. Never switch to three.js, HTML, canvas, PIL, stock footage or AI video, even if Blender is slow or a step fails. Fix it in Blender or report the blocker.

## SECTION 14 - PERMANENT CORRECTIONS (from Video 01 review)
(Added 2026-11-29 from the user's Video 01 review. Where this section conflicts with an earlier one, this section wins. Applies to every future video. User rated Video 01 v1 5/10; repeating any mistake below means the video is rejected.)

VIDEO 01 REVIEW + PERMANENT CORRECTIONS

STEP 0 - SAVE THIS PERMANENTLY
Append this entire message to the END of CLAUDE.md as "SECTION 14 - PERMANENT CORRECTIONS (from Video 01 review)". Do not delete or shorten any earlier section. Where this section conflicts with an earlier one, this section wins. Apply it to every future video. Then rebuild Video 01 (Step 5). Voice is fine: keep the existing narration audio and word timings exactly as they are.

STEP 1 - WHAT WENT WRONG IN VIDEO 01 (compared frame by frame with the reference sample)
Reference sample: about 60 s, 29.97 fps, average motion score about 18 (method in Step 4). Video 01: 20.9 s, 60 fps, average motion score about 9, with near-zero seconds at 1-2 s, 12-13 s and 17 s.

CAMERA (the biggest problem)
C1. Static shots. 0.6-3.4 s (door), 10.5-13.2 s (floor plan) and 16.2-18.1 s (clipboard) barely move. The sample never holds still: every shot pushes, drifts, whips or lunges.
C2. Weak first-person POV. At 0.6-2.2 s the hand is a dark blurry blob at the bottom edge, no sleeve, and the badge is an abstract neon star. The sample shows a sharp gloved hand and white sleeve entering from lower right, holding a real badge wallet about 40 cm from the lens.
C3. Blocked or clipped frames. 3.4-3.9 s the door slab fills about 60% of the frame with a huge blurred doorknob; 3.9-5.2 s the camera is wedged in the door gap and the jamb blocks about 40% of the frame.
C4. Subjects too small. The victim is a tiny shape in the doorway shot (2.4-3.2 s); the wall clock at 14-15 s is a small circle on an empty wall; the plan is far away.
C5. Unmotivated edge crop. 0.6-3.4 s a green-shirt character is cut in half by the right edge.
C6. No angle variety. Almost every shot is eye level and straight on. Missing: low-angle hero, over the shoulder, subject leaning into the lens, whip pans, crash zooms, orbit, dolly through doors.
C7. Lens and focus. Generic focal length everywhere; depth of field focuses on the wrong plane (blurred giant doorknob in front, subject soft).
C8. Only hard cuts. No motion-matched transitions; the sample hides cuts inside camera moves.
C9. Fake top-down. The plan (10.5-13.2 s, 18-19 s) is tilted perspective, almost empty: grey boxes on a flat teal background, no furniture, no characters, no path.

LOOK AND WORLD
L1. Monotone red. Walls, floor and ceiling are all maroon and red, so red annotations and red caption keywords disappear and the frame is muddy. The sample uses a cool blue base with warm amber practical lights (complementary contrast).
L2. Flat lighting. No key or rim separation on characters, weak practical glow. The sample has clear key, rim, bloom and reflections.
S1. Empty sets. Blank walls, a box desk, a bookshelf that reads as a striped texture, almost no props, no bevels. The sample's apartment is fully dressed (appliances, rug patterns, lamps, plants, trim).
CH1. Toy characters. The assistant is a mannequin (cylinder limbs, ball hands, stub legs); the victim is an unreadable pink blob. The sample has believable human proportions, faces and clothes.

STORYTELLING ON SCREEN
A1. Unclear annotations. The green star does not read as a badge; the same red "no" sign is used for two different meanings; circles float around unclear objects; the "key in his pocket" shot (6.2-7.2 s) is unreadable.
H1. Hook fails. In the first 4 s there is no clear role prop, the crisis (body) is tiny and appears late, and there is no obstacle or impossible detail. Conditions (b), (c) and (d) of the hook formula fail.
T1. Stopper text unreadable. Pink text with pink outline on a red wall, overlapping the door top. Timing (0-3.9 s) was correct.
T2. Captions. Smaller than the sample, red keywords on red backgrounds, and captions cover the subject (for example "THE ONLY KEY" over the desk).
P1. Clues not shown. "Called police from the hallway, never went inside" needs a clear plan with the hallway, the assistant figure and a path that stops at the doorway. The reveal has no punch shot on the suspect.
TECH1. 60 fps was used. CLAUDE.md requires 30 fps; 60 fps doubles render time on this PC.
TECH2. Length 20.9 s. This format needs 45-60 s (about 110-150 words). If a script is shorter than about 40 s of narration, do not stretch it: build it, and report "script too short for this format" in one line.

KEEP (these worked): first and last frame both on the clock (good loop), the ghost silhouette idea, the green and red logic, using a top-down plan, stopper text timing.

STEP 2 - PERMANENT CAMERA RULES (Blender implementation)
2.1 RIG: every shot camera is parented to an Empty named CAM_RIG_<shot>. Keyframe the rig for moves; add handheld life with F-Curve Noise modifiers on the camera: rotation 0.6-1.2 degrees, location 0.5-1.5 cm, scale 8-15 frames. Sensor 36 mm, Sensor Fit Auto. Clip Start 0.01 m.
2.2 LENS TABLE:
- POV and room shots: 18-24 mm, camera height 1.60-1.65 m.
- Low-angle hero: 18-24 mm, camera height 0.4-0.8 m, tilt up 15-25 degrees, subject 0.6-1.0 m from the lens leaning toward it.
- Medium and over-the-shoulder: 35-50 mm.
- Macro inserts (eye, teeth, lock, key, clock hands, wound lines): 85-100 mm, 10-40 cm from the subject.
- Top-down plan: ORTHOGRAPHIC camera at exactly 90 degrees, never tilted.
2.3 DEPTH OF FIELD: on for every shot except the top-down plan. Focus Object = an Empty placed on the subject's eyes or the hero prop. F-stop 1.4-2.8 for macro and close-ups, 2.8-4 for medium, 5.6 or more for wide. The subject must always be the sharpest thing in frame.
2.4 EVERY SHOT MOVES: no static hold longer than 6 frames. Each shot starts already in motion. Move types:
- POV walk: forward 0.4-0.8 m per second plus head bob (1.5 cm vertical, about 2 Hz).
- Push-in: 10-20% closer over the shot, ease in and out.
- Crash zoom on reveals: focal 24 to 50 mm over 5-7 frames.
- Whip pan: 70-110 degrees yaw over 5-7 frames, motion blur on (shutter 0.5-1.0), hide the cut inside the blur.
- Arc or orbit: 15-30 degrees around the subject.
- Macro slide: 2-4 cm slide plus a rack focus.
- Top-down: slow 5-10 degree rotation plus a slight zoom.
- Lunge: the subject (dog, suspect, object) moves toward the lens.
2.5 VARIETY PER VIDEO: use at least 7 of these 10 shot types: POV hands, macro, top-down, low-angle hero, over-the-shoulder, high angle, whip pan, crash zoom, dolly through a door or keyhole, orbit. No two consecutive shots with the same size AND angle.
2.6 TRANSITIONS: at least 60% motion-matched (whip pan, push through a door or keyhole, match cut on shape or color, rack focus, fly-through); at most 40% hard cuts.
2.7 NO CLIPPING OR BLOCKING: the camera stays at least 15 cm from every surface unless it is a planned foreground frame. Foreground frames sit only at the edges, are blurred and darker, and cover at most 25% of the frame. Never place the camera inside a door gap or behind a jamb.
2.8 COMPOSITION (9:16): focal point (eyes or hero prop) at 30-45% from the top, in the central vertical band. Medium shots: subject fills at least 45% of the frame height; close-ups at least 70%; macro props at least 50% of the width. No character cut by a frame edge unless it is an over-the-shoulder shot. Keep the bottom 22-30% (caption band), the top 10% and the right 12% (Shorts buttons) free of key details.
2.9 POV HANDS: build a proper first-person arm rig parented to the camera: sleeve, glove or skin hand with five fingers, entering from lower right or lower left, filling 20-35% of the frame, the held prop 35-45 cm from the lens and in sharp focus. Never a blurred blob.

STEP 3 - PERMANENT LOOK, WORLD AND STORY RULES
3.1 COLOR: two-tone palette every time: dominant base hue (about 60% of the frame), complementary accent from practical lights (about 25%), neutrals (about 15%). Walls, floor and ceiling never share one hue; floors and ceilings are darker or desaturated versions. Annotation colors must differ from the dominant background hue by at least 60 degrees on the color wheel; if a palette is red-heavy, walls become desaturated and red is used only for accents.
3.2 LIGHTING: three-point light on every character (key area light at 45 degrees, rim light from behind at 2-3 times the key and colored, fill at 20-30% of the key). Visible practical lamps with emission. A Poly Haven HDRI at low strength for reflections. Subtle world volume fog (density 0.002-0.01) for light shafts.
3.3 EEVEE (Blender 4.2+ and 5.x): raytracing on, high shadow resolution, soft shadows, motion blur on. Bloom no longer exists in EEVEE settings: add a compositor Glare node set to Bloom. AgX view transform with the Medium High Contrast look. The subject is the brightest area of the frame.
3.4 SETS: real-world scale (door 2.1 m, desk 0.75 m, ceiling 2.7 m). Every room is fully dressed: at least 30 props, three depth layers (foreground, midground, background), baseboards, door trim, wall art, rugs with patterns, plants, lamps, clutter. Bevel modifier (0.5-1 cm) on all hard-surface objects; no default primitives visible. PBR textures and models from Poly Haven through the MCP (free). Hero props are modeled in high detail (clock with numerals and moving hands, badge in a leather wallet, a key with teeth).
3.5 CHARACTERS: install and use MPFB (MakeHuman Plugin for Blender, free, CC0 assets, Blender 4.2+) for every human: realistic proportions, skin, eyes, eyebrows, hair, clothes, standard rig. Pose with intent (holding a phone, pointing, sweating, leaning in); faces show emotion. No mannequin or toy bodies. The victim is dressed, in a readable pose, face turned away or softly lit, with a red outline, no blood. Save each character as an asset and reuse it so the look never drifts between shots.
3.6 ANNOTATIONS: glow outlines are built on the real object (inverted-hull outline: Solidify with flipped normals plus an emission material, strength 8-20, picked up by bloom). One meaning per symbol, used consistently: green outline = clue; red outline = victim or danger; neon question mark = unknown; crossed speaker = no sound; green check on an intact lock and frame = no forced entry; translucent ghost = what might have happened. An annotated object fills at least 15% of the frame. Never float a symbol without its object.
3.7 HOOK (0-4 s), stricter: by 2.5 s the viewer must see the crisis clearly at medium size (victim, threat or impossible object), not a tiny shape in the distance. The role prop must be instantly recognizable on a phone screen. Spend the best camera move of the video in the hook.
3.8 STOPPER TEXT: white or yellow fill, 10-12 px black stroke, plus a 60% black rounded backing; 80-100 px font height at 1080 width; inside the top 12-22% of the frame; never over a face or the hero prop; shown 0-4 s.
3.9 CAPTIONS: 70-84 px, white fill, 8 px black stroke, soft drop shadow, 1-3 words per caption, centered at 76-80% of the frame height. Keywords may be green or yellow; red keywords are allowed only on cool or dark backgrounds. If a caption would cover the subject, recompose the shot so the subject sits higher; never shrink or move the caption.
3.10 EVERY CLUE GETS A VISUAL: each spoken clue has its own 1-2 s shot that explains it on mute. Plans must show the rooms, the doorway, the character figure and the path (dotted line stopping at the doorway with a red X when someone "never went inside").
3.11 REVEAL SHOT: slow push-in from medium to extreme close-up on the suspect, eyes shift, sweat bead, colored rim light, then a match cut to the opening image for the loop.
3.12 PACING: shots 0.8-1.8 s, none longer than 2.0 s.
3.13 FRAME RATE: 30 fps always. Never 60.

STEP 4 - NEW QC GATES (add to Section 10; fix and recheck until all pass)
[ ] Motion score: run
ffmpeg -i final.mp4 -vf "fps=10,scale=270:-1,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=motion.txt" -f null -
then average YAVG per second. Target an overall average of at least 14; any second below 6 means that shot must get more camera or subject motion. (Sample: about 18. Video 01: about 9.)
[ ] Contact sheet at 4 fps: no blocked frames, no clipping, no edge-cropped characters, no repeated size plus angle back to back, subject always sharp.
[ ] At least 7 of the 10 shot types used; at least 60% motion-matched transitions; no shot over 2.0 s.
[ ] Every room has at least 30 props and a two-tone palette; annotation hues contrast with the background.
[ ] Every human is an MPFB character with a face, hands and clothes.
[ ] Hook check: crisis clearly visible at medium size by 2.5 s; role prop readable; stopper text and captions pass the contrast rules.
[ ] 30 fps; duration matches the narration; if narration is under 40 s, say so in the report.
[ ] REFERENCE MATCH: keep reference/Sample.mp4 in the project. Extract reference frames for each shot type (POV hand with badge, low-angle hero, macro insert, top-down plan, phone takeover). Before the final render, take an MCP viewport screenshot of each shot and compare it with the nearest reference frame for subject size, camera height, lens feel, light contrast and prop density. Fix until it is comparable.

STEP 5 - REBUILD VIDEO 01 NOW
Keep the script, narration audio and word timings unchanged. Rebuild every visual following Steps 2 and 3 of this section: new MPFB characters (detective hands, businessman victim, assistant), a fully dressed office and hallway, two-tone palette (not monotone red), a real badge wallet, a detailed wall clock stopped at 9:10, a true top-down plan with the hallway and the assistant's path, and a reveal push-in on the assistant before the loop back to the clock. Suggested hook: 0.0 s macro on the clock as the second hand stops with a red flash, crash zoom out; 0.6 s POV gloved hand flips open the badge wallet with a green glow; 1.6 s POV pushes the office door open and dollies in to the victim at the desk with a red outline at medium size; 3.0 s whip pan to the assistant in the doorway, low angle, nervous, red rim light. Render at 30 fps, run every QC gate, save as final/01 - Script 1 - The Stopped Clock v2.mp4, and report in Roman Urdu: file path, duration, motion score average, shot types used, and any remaining limitation.

### 14.1 HOW THESE RULES ARE APPLIED IN THIS REPO (Claude's implementation notes)
- Renders stay on GitHub Actions (laptop 0 load). EEVEE is used when the runner can run it (software OpenGL); otherwise Cycles CPU with the same look rules (AgX Medium High Contrast, compositor Glare bloom, motion blur on), stated in one line in the report.
- MCP viewport screenshots need the live Blender MCP. When it is not connected, the REFERENCE MATCH gate uses draft renders from draft.yml compared side by side with reference frames from Sample.mp4.
- Drafts are reviewed as motion (short low-res clips plus a 4 fps contact sheet and the motion score), never as stills only.
- Precedence note items 1-2 (60 fps, 20-35 s default) are replaced by 3.13 (30 fps) and TECH2 (45-60 s format; a shorter script is built as-is and reported as too short).

## SECTION 15 - 12-SHORT REFERENCE STYLE (added 2026-11-29; wins over Sections 1-14 where they differ)
The user wants videos "exact same" as the 12 reference shorts in `public/Zack D shorts Sample/` (local, git-ignored). Full measured spec: REFERENCE_12.md. Copy the format and craft only; stories, scripts, characters and branding are always our own. Safety rules stay: Blender-only visuals, GitHub Actions renders, CC0 assets, fictional brands, no gore.
15.1 FORMAT: 1080x1920, 30 fps, -14 LUFS. Length follows the script: 25-41 s for how-to/explainer/short story, 60-75 s for POV scenario/long story. This replaces the 45-60 s rule in TECH2.
15.2 TYPES: A how-to hack (2nd person imperative), B how-it-worked explainer, C true odd story (3rd person past, "You see," pivot), D POV scenario (2nd person present, short "but" beats). The variety engine rotates across all four, not only detective stories.
15.3 SCRIPT/VOICE: first word at 0.00 s, mid-action opening line, 150-195 WPM (target 170), no gap over 1.0 s. A/B/C use long chained sentences; D uses 7-8-word beats. End on a payoff or twist; the video ends 0.6-1.1 s after the last word. Voice: Kokoro am_fenrir at speed 0.94 in every video (closest to the reference by the voicetest; reference F0 ~114-265 Hz). Bright, dry and close, with no reverb.
15.4 CAPTIONS (replaces 3.9): DejaVu Sans Bold about 64 px, white, 3 px black outline, hard 4-5 px black drop shadow down-right, sentence case exactly as spoken, no punctuation, no colored keywords, 1-3 words (20 characters or fewer) on one line, switch on word timing with no pop animation, centered at 78% of the frame height, from frame 1.
15.5 NO STOPPER TEXT (replaces Section 3 stopper text and 3.8). None of the 12 references has top text.
15.6 CAMERA (replaces 3.12 shot length; keeps 2.1-2.9 lens, DOF, POV and composition): one continuous flowing camera per sequence. A new framing about every 1 s comes from the move itself. Hard cuts only about every 3-5 s (at most 20 per minute), on a word boundary. Location changes are hidden by flying through walls, floors or windows, by following the hero object, by an object-into-lens wipe, or by a whip. Static frames stay at or below 10%. Median camera speed is at least 45% of frame width per second, with zoom drift around 15-25% per second. Use slow motion on key impacts.
15.7 LOOK: the palette follows the topic. How-to and explainers use bright high-key light with a sky-blue or cyan gradient cyclorama behind a tabletop. Stories use daylight teal or blue interiors. Crime uses dark blue night. Costumes are saturated and complementary to the walls. Shallow DOF (about 64% of the frame soft), complementary cyan/sky plus red/orange palette, frames mid-bright (V about 0.5), saturation about 0.45, bloom on emissives, heavy motion blur on fast moves. Hook: the hero prop is already in action at frame 0, a macro by 2 s, a new place by 3.5 s. Ending: a payoff reveal, a loop to frame 0, or a comic tag.
15.8 CHARACTERS: semi-realistic MPFB humans with strong facial expressions (wince, wide-eyed grin, shock, side-eye, sweat) and full-body motion (walk, climb, crawl, cycle, eat). Hand-posed stills are not acceptable for action beats. The face expression system and body mocap are kit tasks.
15.9 GRAPHICS: in-world 3D annotations: cyan dashed path arrows, up arrows, rotation arcs with numbers, ripple rings on fast objects, a green glow on the hero object, a red silhouette for a victim or missing person, glowing room outlines on ortho plans, a rewind icon for time jumps, thought-bubble frames, X-ray cutaways, paper label tags on props, fictional documents and app UIs. In-world text is allowed. Our own channel name may appear on props, signs and shirts; never theirs, and never a real brand.
15.10 AUDIO: constant ambient underscore bed 6-11 dB under the voice, never silent, with a weak beat; never cut to a beat. About one SFX per second synced to actions, mostly whooshes on every camera move, plus pour, click, impact and buzz. SFX fill the tail after the last word.
15.11 NEW QC GATES (run REFERENCE_12 metrics on every final; script: ref_c in zack_out): hard cuts per minute 20 or fewer; median take at least 2 s; static frames 10% or fewer; median pan at least 45 %W/s; motion score at least 14; WPM 150-195; max word gap 1.0 s or less; caption spec matches 15.4; no top text.
15.12 LICENSED ASSETS (user approved 2026-11-29): Daz Genesis 9 characters and content (Standard EULA: commercial 2D renders and videos OK; the 3D files may never be shared), Mixamo animations, and the user's own phone mocap (MediaPipe via FreeMoCap/BlendArMocap). This replaces CC0-only for characters and motion. Daz and Mixamo files live ONLY in the private repo tahseen-javed/dush-fable-assets (read through the ASSETS_DEPLOY_KEY secret). Any workflow artifact or release that contains them (built .blend, characters.blend) must be 7z AES-encrypted with the ASSET_PASS secret and kept for at most 1 day. Never commit them to this public repo. Final MP4s and PNG frames are fine to publish. Never use Daz content with AI engines (EULA).
15.13 DAZ ASSET WORKFLOW (permanent):
(a) Where things live. All Daz content lives in the PRIVATE repo tahseen-javed/dush-fable-assets:
   - `Content/` is the unpacked DIM library: Genesis 9 Starter Essentials (6 characters: Amala, Fabrice, Kat, Laura, Matt, Ty) plus free items (EG Kin character, Kin Hair, dForce Angie Jeans Outfit, Kin Poses, Be Seated poses).
   - `archives/<zip>/` holds original zips split into 95 MB parts, with a SHA256 file: Genesis 8 F/M Starter Essentials, Pavilion Walkway, Blender_West_Park, Blender_Secret_Garden, Blender_Secret_Underground. Rebuild a zip with `cat part* > x.zip` and check the SHA256.
   - There is no permanent local copy; the laptop disk is small. To add items, clone the repo with `--filter=blob:none --sparse` into `zack_out/DazLib`, add, push, check HEAD, then delete the clone and the source zips.
(b) Adding new free items:
   - The user is logged in to daz3d.com in Chrome (account email kept private).
   - Add $0 items to the cart and place the order only when the total shows $0.00. The saved billing address is the user's.
   - Download via the Product Library links.
   - Unzip the IM*.zip `Content/` into DazLib, or split big non-DIM zips into `archives/`.
   - Commit and push. Make sure local HEAD equals remote HEAD before deleting any zip from Downloads.
   - Never push to the public repo.
(c) Runners: dazkit.yml / produce read the repo with the ASSETS_DEPLOY_KEY secret. Diffeomorphic import_daz 5.3.0 (GPL) is downloaded from GitHub at run time. Import with fitMeshes="MORPHED" (no Daz Studio needed). On Linux, link `data/DAZ 3D` to `data/Daz 3D` because some products use the other case.
(d) Expressions: Genesis 9 FACS (285 controls on the rig, `facs_*`). Recipes are in kit/daz_chars.py (creepy_grin, pain_wince, shock, suspicious).
(e) Never use Daz content with AI tools. Final MP4 and PNG files are fine to publish. Any .blend that contains Daz content must be encrypted (15.12).
15.14 3-SECOND HOOK RULE (user, 2026-11-30, every video; overrides 15.5 for 0-3 s only):
- The first 3 seconds must make the viewer stop instantly. Spend the strongest image of the video there: the hero subject is already in motion at frame 0, there is an impossible or contradictory visual, and a macro or scale reveal happens by 2 s.
- Show a full HOOK TEXT from frame 0 to 3.0 s:
  - Wording: 3-6 punchy words that add tension or contradiction, not a copy of the first spoken line. Example: "SHARKS BEAT EVERY TREE".
  - Style: bold DejaVu Sans Bold in ALL CAPS, white with 1-2 yellow keyword words, thick black outline plus hard shadow, about 90-110 px.
  - Position: upper third (14-24% from the top), never over the subject's face.
- At 3.0 s it pops off with a quick scale-out and a whoosh. After that, only the normal 15.4 captions remain.
- QC: frames at 0.0/0.5/1.0/2.0/3.0 s must show the hook text plus a moving hero subject.
