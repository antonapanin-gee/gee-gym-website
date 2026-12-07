# GEE GYM — Reels Brand Guide

Source of truth for every GEE GYM video edit. Built from `brand/references/`
(GEE_GYM_LOGO.png, GEE_GYM_LOGO.jpg, REFERENCE-kinetic-type.md), the GEE GYM
website (`styles.css`), and the owner's prompts (PROMPT-FOR-CLAUDE-CODE.md,
PROMPT-REEL-FEATURES.md). Anything the references do not settle is marked
**[CONFIRM]**. Do not invent past it.

## 1. Canvas
| Item | Value |
|---|---|
| Size | 1080 × 1920 px, 9:16, portrait only (never horizontal or square) |
| Frame rate | 30 fps **[CONFIRM]** (match source if it is 30; iPhone .MOV is usually 30 or 60) |
| Length | 15–25 s, loopable ending where possible |
| Safe zone, top | 0–250 px: no text (profile/name overlay) |
| Safe zone, bottom | 1500–1920 px (bottom 420 px): no text (caption, buttons) |
| Safe zone, sides | 60 px left and right; the right 140 px from y=1100 to 1500 also holds the like/comment/share icons, so keep text off it |
| Text-safe box | x 60–940, y 250–1500 |
| Horizontal source | Smart-crop to fill 9:16, subject centred. No black bars, no letterboxing, no blurred fill |

Safe-zone numbers are standard Instagram Reels UI clearance, not measured from
the references. **[CONFIRM]** against a real preview before posting.

## 2. Colour
Logo copper sampled from `GEE_GYM_LOGO.png` (opaque pixels, by luminance).

| Token | HEX | Use |
|---|---|---|
| `bg-deep` | `#07060A` | Website base. End-lockup background |
| `bg` | `#0E0C13` | Plates and the background behind text blocks |
| `copper-dark` | `#85512B` | Logo shadow end (2nd percentile) |
| `copper` | `#AD764D` | Logo midtone (median). Primary accent: labels, underline bars, mask-wipe fill |
| `copper-light` | `#D69D6F` | Logo highlight end (98th percentile). Accent words on dark footage |
| `text` | `#F6F1F7` | All display and secondary text |
| `muted` | `#A49CAB` | Mono labels on dark plates |
| `pink` → `violet` | `#FF2E93` → `#9B4DFF` | Website gradient. **[CONFIRM]**: the Reels brief says "copper-on-black elegance" and the kinetic reference leaves the palette open. Default: **not used in Reels** |

- Flat colour only on type and UI elements. No gradients on text, no glassmorphism.
- Channel-split / misregistration accent (copper vs `text`, 6 px offset) is allowed only on impact frames (≤ 2 frames at a hit).

## 3. Type (three-level system, from REFERENCE-kinetic-type.md)
| Level | Font | Weight | Size @1080w | Tracking | Line height | Case |
|---|---|---|---|---|---|---|
| Display (scream lines, hook, features, price) | Unbounded | 800 | 120–180 px (2–3 words); min 96 px | −2% | 0.95 | UPPERCASE |
| Secondary | Inter **[CONFIRM: kinetic ref asks for a "bold grotesque"; Inter is the site's body font]** | 700 | 48–64 px | 0 | 1.1 | Title or UPPER |
| Mono labels (24/7, HALLANDALE BEACH, $ facts) | JetBrains Mono **[CONFIRM: no mono font is in the brand]** | 700 | 30–36 px | +12% | 1.0 | UPPERCASE |

- Alignment: left-aligned at x=80 by default. Centred only for the hook and the end lockup.
- Outline/shadow: none. For legibility put a `bg` plate behind the text at 85% opacity with 24 px padding, or darken the footage locally. No drop shadows, no strokes.
- Max 5 words per pop-up, stacked poster-style: one word per line, max 3 lines. Size = the largest that fits the 876 px text box (cap 150–180 px, floor 96 px), uniform within a stack.
- Every text line, mono labels included, sits on its own flat `bg` plate (85%) so it reads over white walls and LED light.

## 4. Pop-up / flyout motion (from REFERENCE-kinetic-type.md)
| Element | Spec |
|---|---|
| Entrance | Spring scale 0.6 → 1.08 → 1.0, 9 frames at 30 fps (~300 ms), per-letter stagger 1 frame (~33 ms) |
| Exit | Mask wipe through the letterforms, left→right, 6 frames (200 ms). No fades |
| Hit timing | Each entrance lands on a music beat. In the opening, something lands on every beat |
| Camera | Punch-in 100% → 108% over the shot on hit shots. No random drift |
| Hold | Minimum 0.8 s readable hold per pop-up |
| Banned | Soft fades, cartoon bounce, particles, stock HUD, Canva look, glassmorphism, emoji |

## 5. Captions (spoken words only)
- Burned in, Inter 700, 56 px, `text` on a `bg` plate at 85%, centred at y=1380.
- Max 4 words per line, 2 lines. Key word highlighted in `copper-light`. Words pop on at speech timing, with no karaoke sweep.

## 6. Logo
| Item | Spec |
|---|---|
| File | `brand/references/GEE_GYM_LOGO.png` (604 × 480, transparent). The JPG is a colour reference only |
| Where | End lockup only. No corner bug during the Reel **[CONFIRM]** |
| Background | `bg-deep`, or an abstract Veo clip dimmed to ≤ 42% so the logo reads on near-black |
| Size | 60% of frame width = 648 px wide (aspect locked, 515 px tall) |
| Position | Centred horizontally, centre at y=860 |
| Opacity | 100% |
| Timing | Last 2 s. Enters with a mask wipe (6 frames) on a beat and holds to the end |
| Never | Stretch, recolour, add glow/shadow/bevel, or place on busy footage |

## 7. Content structure and timing
| Part | Time | Spec |
|---|---|---|
| Hook | 0–2 s | Strongest shot + biggest line, Unbounded 800 at 160–180 px, centred at y=760. Cold open, no intro |
| Features | ~2–16 s | 5–7 shots, one feature per shot, 1.5–2.5 s each, 2–5 words plus an optional mono label |
| Price | 1.5 s | "$119/MONTH", display level, plain. Never "only", never justified |
| End lockup | last 2 s | `bg-deep` background, logo (§6), then "GEE GYM — HALLANDALE BEACH" (mono 34 px, `copper-light`, y=1230) and "Link in bio" (Inter 700, 44 px, `text`, y=1310) |

- Cuts: hard cuts on the beat. Mask-wipe transitions are allowed on feature changes. No dissolves.
- Loop: the last frame should cut cleanly back into the hook shot.

## 8. Footage grade
- Keep it real and natural. Warm-neutral, slight contrast lift (+8%), saturation −5%, blacks pulled toward `#07060A`. **[CONFIRM]**: no graded footage reference has been provided.
- No LUT looks, no heavy teal-orange, no beauty filters.

## 9. Audio
| Item | Spec |
|---|---|
| Music | Energetic, clean electronic/house, 110–128 BPM **[CONFIRM: no music reference]**. Owner supplies a licensed track, or it is generated |
| Music level, no voice | −14 LUFS integrated, true peak ≤ −1 dBTP |
| Music under voice | Ducked to −24 LUFS (about 10 dB under the voice) |
| Voice | −16 LUFS |
| Source audio | Gym ambience removed by default **[CONFIRM]** |

## 10. Verbal identity
- Voice: private, calm, premium, confident. Short statements of fact, 2–5 words. No shouting.
- Every line must match the brand and the feature visible in that shot.
- Approved territory: private, members-only, calm, spotless, premium, pro, 24/7, no crowds, no contracts, your hours, your space, train in peace.
- Banned: "beast mode", "no pain no gain", "crush it", "grind", "cheap", "deal", "sale", "hurry", "limited time", "only $…", discount language, exclamation marks, emoji.
- English only (US).

## 11. Do / Don't
**Do:** real footage from inside the club; one idea per shot; beat-locked hits; copper accents on black; $119/MONTH as a fact; frame-check against references before delivery.

**Don't:** invent facts or show a feature that isn't on screen; make medical promises; bash competitors; show people without consent; use AI-generated footage presented as the real gym **[CONFIRM]**; publish anything without owner approval.

## 12. Templates (`brand/templates/`)
- `kinetic_type.py`: renders every pop-up and the end lockup to this guide (spring 0.6→1.08→1.0 over 9 frames, 1-frame letter stagger, copper mask-wipe exit, plates, safe-zone asserts).
- `reels/build_reel.py <timeline.json> <footage_dir> <out.mp4>`: cuts, punch-in, grade, overlay. 1080×1920, 30 fps, silent AAC track.
- A Reel is defined by a `timeline.json` (see `reels/features-01/timeline.json`): shots (`src`, `in`, `dur`), popups (`lines`, `start`, `end`, `label`, `align`, `anchor_y`/`center_y`), lockup.
- Fonts: `brand/fonts/` (Unbounded 800, Inter 700; SIL OFL). Mono: JetBrains Mono Bold (system).
- Delivery encode for Drive/IG: 2-pass H.264, 4.8 Mb/s, about 9 MB per 15 s.

## [CONFIRM] list
1. Palette: copper-on-black only, or the website's pink→violet too?
2. Secondary font: Inter, or another bold grotesque?
3. Mono label font (JetBrains Mono proposed).
4. Frame rate: 30 fps?
5. Safe-zone px: check in a real IG preview.
6. Logo appears only in the end lockup (no corner bug)?
7. Footage grade: no reference supplied.
8. Music: genre/BPM, and who supplies the licensed track.
9. Keep or remove the shoot's original audio.
10. AI-generated shots (Veo) inside a Reel that shows the "real gym": allowed, and where?
