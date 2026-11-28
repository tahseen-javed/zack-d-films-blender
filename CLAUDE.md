# CLAUDE.md — 3D Blender Videos

Project memory for this repo. Read fully before every build.

## PRECEDENCE NOTE (added 2026-11-28, assumption stated per Section 0)
The user's earlier permanent decisions stay in force wherever the master prompt below differs, until the user changes them:
1. **Where it renders:** GitHub Actions (laptop 0 load, C: 0%). Not local. Render profile = `quality` (Cycles CPU, every frame rendered by Blender at true 60 fps, 32 spp), not the EEVEE / 30 fps / 48-sample / local-render line in Section 8.
2. **Length:** default 20–35 s (user rule). Use a longer video (up to 60 s) only when the user's script is that long.
3. **Assets:** CC0 only (Poly Haven materials/HDRIs; CC0 characters from MakeHuman, Quaternius, Kenney, Poly Pizza CC0). No CC-BY or Sketchfab non-CC0 unless the user says so (Tier A in Section 6 is limited to CC0).
4. **Assembly:** every pixel is a Blender render; parallel chunks are joined and mixed with FFmpeg in Actions (`produce.yml`). The Blender-VSE-final-render line in Section 8 is not implemented; captions and stopper text are still Blender text objects.
5. **Before each video:** state the estimated time and the token budget (100k–200k, hard max 200k) in one line, then continue without asking. Final files go to `C:\Users\Hp Pro Book\Documents\Dush Fable 3D Blender videos`.
6. **Voice:** Kokoro `am_michael`, American English, calm but energetic (permanent).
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
