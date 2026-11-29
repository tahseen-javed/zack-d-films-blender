# REFERENCE_12.md — reverse-engineered spec of the 12 reference shorts

Source: `public/Zack D shorts Sample/` (12 shorts; local only, `*.mp4` is git-ignored, never pushed).
Measured 2026-11-29 with ffprobe, ffmpeg (scdet, signalstats, ebur128), OpenCV (LK optical flow + RANSAC affine per frame, HSV histogram + forward-backward tracking for cuts) and faster-whisper small.en (word timestamps), plus frame-by-frame review of 1 fps sheets, 10 fps sheets of the first 6 s, hook sheets and full-res crops.
Raw data: `E:\Moved_from_C\Downloads\zack_out\ref12\V01..V12\info.json` (+ words.json, perframe.npz, sheets).
CLAUDE.md Section 15 turns this file into rules. We copy the FORMAT and CRAFT, never their stories, characters, scripts or branding.

## 1. Per-video measurements

| # | Short (topic) | Dur s | Hard cuts/min | Median take s | Static % | Pan %W/s | Zoom %/s | Motion | WPM | Max gap s | Words/sent | LUFS | Voice F0 p10-p90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V01 | How To Make A Knife From Milk | 32.9 | 18 | 1.13 | 10 | 57.2 | 24.3 | 15.27 | 170 | 0.66 | 18.0 | -14.1 | 123-284 |
| V02 | How Old Drive Through Banks Worked | 24.1 | 37 | 0.7 | 14 | 83.1 | 26.8 | 20.7 | 195 | 0.82 | 25.3 | -14.1 | 114-294 |
| V03 | How To Cut A Bagel Into Linked Halves | 40.73 | 1 | 40.67 | 1 | 33.2 | 3.2 | 10.65 | 150 | 0.84 | 16.7 | -14.0 | 109-281 |
| V04 | Caregiver Took A Patient's House For $5 | 38.82 | 14 | 3.47 | 2 | 48.7 | 16.2 | 22.9 | 182 | 0.76 | 23.2 | -9.5 | 113-266 |
| V05 | How Gamers Ruined A Virtual Funeral | 37.18 | 15 | 2.94 | 3 | 23.2 | 11.5 | 15.61 | 153 | 0.66 | 23.2 | -14.1 | 104-227 |
| V06 | The Stray Bullet That Changed Direction | 30.84 | 31 | 1.26 | 7 | 95.2 | 58.4 | 18.14 | 173 | 0.7 | 29.0 | -9.3 | 113-244 |
| V07 | How The Cheerleader Effect Works | 30.79 | 16 | 2.92 | 1 | 29.7 | 13.6 | 16.81 | 166 | 0.64 | 27.7 | -14.1 | 113-280 |
| V08 | Creating A Lamp Using A Balloon | 29.49 | 28 | 1.03 | 24 | 34.8 | 15.5 | 17.4 | 190 | 0.9 | 18.2 | -10.2 | 120-270 |
| V09 | The Dog That Didn't Growl (= old Sample.mp4) | 60.44 | 10 | 3.92 | 11 | 102.9 | 10.9 | 14.78 | 169 | 1.02 | 7.6 | -11.9 | 114-245 |
| V10 | Trapped In A Car With No Brakes | 74.16 | 12 | 2.7 | 15 | 59.3 | 26.6 | 20.3 | 151 | 0.78 | 7.5 | -14.1 | 119-248 |
| V11 | The Janitor Who Exposed A Murder | 60.23 | 18 | 2.21 | 5 | 75.5 | 26.4 | 19.26 | 161 | 1.02 | 17.7 | -11.3 | 113-263 |
| V12 | How To Sneak Thanksgiving Into A Movie Theater | 63.67 | 8 | 2.92 | 1 | 91.9 | 31.0 | 18.51 | 174 | 0.72 | 22.4 | -14.0 | 115-264 |
| **Median** | | **38.0** | **15.5** | **2.9** | **6** | **58** | **20** | **17.5 (mean)** | **170** | **0.8** | | **-14** | **~114-265** |
| Our 01 v2 | The Stopped Clock v2 | 20.9 | **74** | **0.9** | **28** | **29** | 20.3 | 17.17 | 186 | 0.48 | | -14.5 | **103-156** |

Definitions: hard cut = histogram break or tracking loss between two frames. Take = camera run between hard cuts. Static % = frames with almost no camera move. Pan %W/s = median camera translation, as % of frame width per second. Zoom %/s = median scale change. Motion = the Section 14 YAVG motion score.

**The main finding:** our motion score already matched (17.2 vs 17.5). The editing grammar was wrong, though. We hard-cut every 0.8 s and sat static 28% of the time. The references keep ONE camera flowing: they change framing about every second through the move itself, hard-cut only every ~4 s, and are static only ~6% of the time. Their pan speed is 2x ours.

## 2. Technical format
- 1080x1920, 29.97 fps (30000/1001), H.264 yuv420p at 2-4 Mbps. AAC 44.1 kHz at 128 kbps.
- Duration falls in two clusters:
  - 24-41 s: how-to, explainer and short story (8 of 12);
  - 60-74 s: POV scenario and longer true story (4 of 12).
- Loudness is -14 LUFS (half of them run hotter, at -9 to -12, with true peak above 0). We master at -14 LUFS with true peak -1.

## 3. Content types (the same grammar for all)
| Type | Examples | Narration |
|---|---|---|
| A. How-to hack | knife from milk, bagel linked halves, balloon lamp, sneak Thanksgiving | 2nd person imperative/future ("Pour in the milk, then…", "She'll need to…") |
| B. How it worked / explainer | drive-through banks, cheerleader effect | 3rd person past or general present ("When he dropped the money… it would get sent…") |
| C. True odd story | caregiver, virtual funeral, stray bullet, janitor | 3rd person past ("She climbed through the window…", "You see, …" pivot) |
| D. POV scenario | dog that didn't growl, car with no brakes | 2nd person present, short sentences, many "but" |

## 4. Script and pacing
- The first word is at **0.000 s** in all 12. There is no intro, no greeting and no title. The opening line drops the viewer into the middle of the action ("He shot the pistol and as it kicked upward…", "She climbed through the window…").
- Speed is **150-195 WPM (median 170)**.
- Pauses: the mean gap between words is 0.03-0.08 s, the largest gap is never over ~1.0 s, and there is no dead air.
- Sentences depend on the type:
  - Types A, B and C chain long run-on sentences of 17-29 words, joined with "and", "then", "but", "until", "which" and "once".
  - Type D uses short 7-8-word beats with a "but" twist on almost every line.
- Story arc:
  - the action hook;
  - escalating steps or facts;
  - a "You see," / "But" pivot that explains;
  - a payoff or twist in the last line ("…to give you a milk knife that can cut through fruit"; "…the dog does not bark").
- The video ends **0.6-1.1 s after the last word**. Exceptions: V10 runs 2.4 s and V12 runs 9.5 s with a visual tag.
- Some end on a loop: in V11 the first frame (a hand on the wall) equals the last frame.

## 5. Captions (measured at full res)
- Font: Verdana Bold look. Our free equivalent is **DejaVu Sans Bold** (Bitstream Vera lineage, same shapes).
- Size: ≈ **64 px** at 1080 width (text box about 80 px tall, ascender to descender).
- Style:
  - pure **white** fill;
  - thin **black outline (~3 px)**;
  - **hard black drop shadow ~4-5 px down-right** (no blur).
- Case: **sentence case exactly as spoken** ("then mix in", "a special elevator"). Only a sentence start or a proper noun is capitalised. No punctuation, no ALL CAPS, **no coloured keywords**, no emoji.
- **1-3 words** per caption (≤ ~20 chars) on a single line, switching on word timing about every 0.4-0.6 s. No pop or scale animation: they switch instantly.
- Position: centered at **78% of the frame height**, present from frame 1 to the last word.
- **There is no stopper or title text at the top** in any of the 12 (V09/Sample included).

## 6. Camera (the core)
- **One continuous flowing camera.** Hard cuts come every ~4 s (median 15.5/min), but a new framing appears about every 1 s through motion. V03 is a single 40-s take.
- The camera **never rests**: it is static only ~6% of the time. Median pan is ~58% of frame width per second, and median zoom drift ~20%/s.
- Signature moves, roughly by frequency:
  1. **Follow-the-hero-object**: the camera chases the money, bullet, bagel or knife and passes *through* walls, floors, windows and tubes to the next location. This is how location changes are hidden (V02, V06).
  2. **POV hands with sleeves** in 7/12: badge wallet, pistol, steering wheel, bagel, milk carton.
  3. **Macro inserts** at very shallow DOF: lock, wound marks, curd, glue thread, the bullet on a tile.
  4. **Object-into-lens wipe**: a phone or hand is pushed into the lens, then pulls out in a new place (V04).
  5. **Whip pans** with heavy motion blur, and **crash pushes**.
  6. **Low-angle hero and dutch tilts** of 10-25°, with characters leaning into the lens.
  7. **Orbit and arc** around characters.
  8. **True top-down ortho plans**: fully furnished, on a flat cyan backdrop, with glowing room outlines (V09, V11); also top-down traffic (V10).
  9. **Slow-motion beats**: the bullet, the muzzle blast as the transition.
  10. **Over-the-shoulder on screens**: phone UI, monitor.
- Hard cuts, when they happen, land on a word boundary and usually on a contrast change (bright to dark, or a new location).

## 7. Look
- Semi-realistic **game-cinematic PBR**. Each video has its own palette, chosen by topic:
  - **bright high-key** for how-to and explainers: a flat **sky-blue or cyan gradient cyclorama** behind a tabletop (V01, V03, V08) or a cyan sky (V06);
  - daylight interiors with teal or blue walls (V04, V07, V09);
  - **dark blue night** for crime and drama (V02, V05, V11, V12).
- Saturated complementary costume-vs-wall colours: purple or pink shirts against teal walls, red against blue.
- Shallow DOF, soft bloom on emissive annotations, strong motion blur on fast moves, clean AgX-like highlights, no film grain.

## 8. Characters (most important)
- **Semi-realistic, stylized-real humans**, Character Creator or Daz quality. Adults, elderly and kids, of all skin tones.
- Detail level:
  - real hair cards;
  - SSS skin;
  - wrinkled cloth;
  - role costumes (scrubs, apron, police, lab coat).
- **Very expressive faces**: exaggerated wince, wide-eyed creepy grin, shock, suspicious side-eye, nervous sweat. Their acting carries the story on mute.
- **Full-body motion**: climbing through a window, crawling, walking, cycling, eating, handcuffing. This looks like mocap, not hand-posed stills.
- They never lip-sync to the narrator. The only voice is the narrator.

## 9. In-frame graphics (annotations)
These are all built in-world as 3D with emission and bloom:
- **Arrows and motion**:
  - cyan dashed path arrows, cyan up arrows;
  - rotation arcs with a number ("180°");
  - pink and red arrows;
  - cyan ripple rings trailing fast objects.
- **Highlights**:
  - green glow on the hero object (clue or selection);
  - yellow silhouette for a target;
  - red glowing human silhouette for a victim or a missing person;
  - glowing red and green room outlines on plans.
- **Icons and symbols**:
  - stop-sign icon;
  - rewind icon ("days earlier");
  - X / ♥ app buttons;
  - crossed-out icons;
  - measurement readouts ("-8.30°").
- **Cutaways**: thought-bubble cloud frames, and X-ray cutaways (the brain inside a head, a turkey inside a fake belly).
- **In-world text** is allowed:
  - paper tags on props ("WATER", "ETHANOL", "TONGS");
  - fictional documents (cheques, deeds);
  - phone lock-screen notifications;
  - fictional apps ("Spark");
  - memorial frames.
- **Channel branding is placed in-world**: on pots, bottles, T-shirts, wall graffiti and shop signs. We use our own channel name, never theirs.
- Real brands do appear in their videos (a car logo, a sponsor appliance). **We do not copy that**: we use fictional brands only.

## 10. Audio
- **Narrator**: an energetic male storyteller with a **wide pitch range (F0 ~114-265 Hz)** and a lively, smiling, slightly sarcastic delivery. Kokoro am_michael (ours) measures 103-156 Hz, which is flatter. Fix: a more animated take, or test other Kokoro male voices with the user's approval, because the voice rule is permanent.
- **Bed**: a constant music and ambience bed 6-11 dB under the voice, never silent. Flatness 0.26-0.6 means a mix of tonal and noise.
- **SFX**: about 0.6-1.0 hits per second, synced to on-screen actions: whooshes on moves, pours, clicks, impacts, the muzzle blast, a phone buzz, a crowd. SFX also fill the ~0.7-s tail after the last word.
- **Master**: -14 LUFS, voice on top.

## 11. Blender recipe (how we reproduce each item with free tools)
| Need | How in Blender (free, CC0 where possible) |
|---|---|
| Continuous camera | One camera per *sequence* (not per shot). A long keyframed path, Follow-Path, or Child-Of on the hero object, with focus tracking. Hard cuts only at ~4 s. Hide location changes by flying through geometry. |
| Follow-the-object | The hero object animates along a curve. The camera uses Child-Of plus damped offset keys, with motion blur. |
| Object-into-lens wipe | The prop is keyed to fill the lens on the last frames, then the next sequence starts filled. |
| POV hands | The MPFB arm rig parented to the camera (already in kit). |
| Characters | MPFB (CC0). Needs a **facial expression system**: MPFB face rig and expression poses, or shape keys. Needs **body mocap**: CMU mocap (free for any use, not CC0, so it needs the user's OK) retargeted to the MPFB game_engine rig. |
| Look | AgX Medium High Contrast. A gradient-cyc world for how-to. Glare bloom. Shallow DOF. Motion blur. |
| Annotations | `kit/povkit.py` hull/glow, plus new: dashed path arrows, rotation arc with number, ripple rings, thought bubble, X-ray cutaway shader, rewind icon, paper tags. |
| Captions | Blender text in the CAP scene: DejaVu Sans Bold 64 px, white, 3 px outline, hard 4-5 px shadow, sentence case, 1-3 words, 78% height. |
| Audio | Kokoro, then words from faster-whisper, a CC0 music bed at -8 dB under the voice, SFX on every action, loudnorm -14. |

## 12. Hook (0-4 s) and ending, all 12 checked (frames at 0.0/0.5/1.0/2.0/3.5 s and the last frame)
- **Frame 0.0**: the hero prop is already in action in the hands or with the character: milk pouring, cash in a hand, a knife in a bagel, a body halfway through a window, a pistol firing, a selfie phone, a needle in a glue bottle, a badge wallet, the steering wheel at speed, a hand on a hot wall, a turkey shoved into a belly. There is no establishing shot and no title.
- **0.5-2.0 s**: a macro or extreme close-up of that prop, or a push onto the character's reaction.
- **By ~3.5 s**: a new location or angle has been reached through a move (a fly-through, a pull-back, or a top-down plan).
- **Caption**: appears with the first word (≤0.1 s).
- **Endings come in 3 kinds**:
  - (a) **Payoff reveal**: the finished result presented by a happy character, or a glowing lamp (how-to).
  - (b) **Loop to the opening frame**: V02 money in a hand, V11 hand on the wall. The last frame equals the first.
  - (c) **Comedic or ironic tag shot**: V12 kid with a turkey leg, V09 police with the dog.
  - V10 cuts to black. V06 ends on a flatline, which we never do (no tragedy).

## 13. Extra measurements (part D: color, caption sync, transitions, DOF, music, SFX, timbre)
| # | Brightness | Saturation | Top hues | Sharp area | Captions/s | Caption offset median / p90 abs (s) | Music bpm (beat str.) | Voice centroid Hz | First-vs-last frame diff |
|---|---|---|---|---|---|---|---|---|---|
| V01 | 0.667 | 0.387 | red, cyan, sky | 0.31 | 1.16 | 0.017 / 0.26 | 74 (0.04) | 3636 | 52.5 |
| V02 | 0.416 | 0.58 | sky, cyan, red | 0.53 | 1.08 | -0.095 / 0.173 | 130 (0.04) | 3331 | 27.7 |
| V03 | 0.574 | 0.298 | cyan, red, sky | 0.25 | 0.93 | -0.108 / 0.225 | 111 (0.03) | 3942 | 52.9 |
| V04 | 0.473 | 0.454 | red, cyan, violet | 0.57 | 1.24 | 0.036 / 0.226 | 103 (0.03) | 3344 | 88.1 |
| V05 | 0.327 | 0.448 | sky, cyan, red | 0.35 | 1.02 | 0.005 / 0.217 | 128 (0.05) | 2575 | 73.3 |
| V06 | 0.606 | 0.255 | cyan, orange, red | 0.28 | 1.1 | 0.016 / 0.165 | 122 (0.07) | 3296 | 73.5 |
| V07 | 0.536 | 0.45 | red, cyan, sky | 0.38 | 1.14 | 0.024 / 0.189 | 92 (0.05) | 3397 | 67.8 |
| V08 | 0.69 | 0.626 | cyan, pink, sky | 0.47 | 1.19 | 0.019 / 0.191 | 78 (0.07) | 2788 | 86.6 |
| V09 | 0.572 | 0.5 | sky, blue, cyan | 0.4 | 1.03 | -0.004 / 0.188 | 115 (0.04) | 3143 | 70.0 |
| V10 | 0.411 | 0.276 | cyan, red, orange | 0.34 | 0.98 | -0.087 / 0.241 | 128 (0.03) | 3824 | 102.5 |
| V11 | 0.431 | 0.453 | red, cyan, orange | 0.51 | 1.1 | -0.036 / 0.221 | 120 (0.04) | 3274 | 5.1 |
| V12 | 0.322 | 0.459 | sky, red, cyan | 0.28 | 1.07 | 0.01 / 0.234 | 136 (0.03) | 3435 | 82.7 |

**Medians:** brightness 0.504, saturation 0.452, sharp area 0.365 (so ~64% of the frame is out of focus = shallow DOF), captions 1.09/s, caption offset 0.007 s (p90 0.219 s), voice centroid 3337.5 Hz.

**Words per caption (all 12):** 0: 3%, 1: 16%, 2: 32%, 3: 34%, 4: 11%, 5: 4%, 6: 0%

**Hard-cut transition types (all 12):** whip/motion cut 99, straight cut 10, match cut (similar colors) 6, hard contrast cut 6

**SFX onset types (all 12):** whoosh/air 314, impact/thud 0, click/tick 11, other 34

**What these numbers mean for our builds:**
- **Color**: mid-bright frames (V ≈ 0.50) and rich saturation (≈ 0.45). The palette is almost always **cyan/sky plus red/orange**, a complementary pair, in 11 of the 12.
- **DOF**: about 64% of every frame is out of focus. Use shallow depth of field always (f/1.4-2.8 equivalent), and keep only the subject sharp.
- **Captions**: about 1.1 changes per second, appearing exactly on the word (median offset 0.00 s, 90% within 0.22 s). 2-3 words in 66% of captions, 1 word in 16%, 4-5 words in 15%.
- **Transitions**: 82% of hard cuts are hidden inside a whip or motion. Only 8% are plain straight cuts. 5% are colour-match cuts and 5% are hard contrast cuts.
- **Music**: a weak beat everywhere (beat strength 0.03-0.07). The bed is an ambient underscore, not beat-driven music. Never cut to a beat.
- **SFX**: dominated by whooshes and air on camera moves (314 detected). Impacts sit under the voice. A whoosh goes on every move.
- **Voice timbre**: bright, close and dry (spectral centroid ~3.3 kHz). No room reverb.
- **Loop**: V11 is a true loop (diff 5); V02 is a near loop (28). Others end on a payoff or tag shot.

## 14. Voice chosen (voicetest run 46270021427, same test lines, same measurement)
| Voice | WPM | F0 p10/p50/p90 Hz | Range (semitones) |
|---|---|---|---|
| Reference median | 170 | 114/170/265 | 14.6 |
| **am_fenrir 1.0 (chosen, used at speed 0.94)** | 203 | 109/145/214 | **11.7** |
| am_puck 1.0 | 214 | 96/122/187 | 11.6 |
| am_michael 1.0 (old) | 185 | 100/126/159 | 8.1 |
| am_liam / eric / echo / adam / onyx | 214-237 | lower or flatter | 4.8-9.4 |

am_fenrir is the closest Kokoro voice. It is now the permanent channel voice for every video; samples are in `zack_out/voicetest/`. Speed 0.94 brings it to about 170-190 WPM.
