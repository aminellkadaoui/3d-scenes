# Lessons log

Short rules learned from real projects. Newest at the top. `3d-scenes-retro` appends here; rules confirmed in a second project get promoted into the reference files and marked `Proven`.

Format: `- [YYYY-MM-DD] [area] Rule — evidence (project) — status`

- [2026-11-11] [quality] "Final render looks soft, details gone" (not resolution): compositor OIDN Denoise smears fine detail, worst on emissive screens (UI text) and keyboard legends; at 256 EEVEE samples mute it. Pixel filter 1.5 → 1.0. Motion blur only around the cut (keyframe Shutter 0 → 0.5 → 0). Measured edge detail +21 % on the same frame — laptop-to-money v2 — Proven
- [2026-11-11] [motion] "Never stop, linear like a null" does NOT mean delete the accent move: keep two layers — constant linear drift on a parent + the mountain match-cut move on a child; removing the accent killed the match cut — laptop-to-money v2 — Proven
- [2026-11-11] [motion] A camera move that crosses a cut must be symmetric around the cut (cut−N → cut+N) so its mountain peak lands on the cut together with the object's spin peak; verify by sampling camera world speed — laptop-to-money v2 — Proven
- [2026-11-11] [camera] Camera angle follows the hero: one hand-framed station per hero state (closed / open / swapped), hero centred, headroom above when it grows up; key rig AND camera local position — laptop-to-money v2 — Proven
- [2026-11-11] [camera] When the user moves an unanimated camera, the edit persists on every frame — compare its location with the last known value to see what changed, then key it — laptop-to-money v2 — Proven
- [2026-11-11] [timing] "Make the shots longer" = stretch around the cut (f' = cut + (f−cut)×k) so every peak stays on the cut; "+" = 25–30 % — laptop-to-money v2 — Proven
- [2026-11-11] [environment] Floor in a black void: fade it into the exact backdrop colour by view angle AND radial distance; a bigger plane alone always leaves a horizon line — laptop-to-money v2 — Proven
- [2026-11-11] [lighting] Floor light = very diffused, low, fades fast; diffuse-only (specular 0) so a glossy floor shows no light rectangles; don't add "new-looking" strong lights — laptop-to-money v2 — Proven
- [2026-11-11] [materials] "Reflective feel" = raise roughness toward the hero's lacquer (~0.4), keep the texture; a mirror in a void reflects black and looks dead; never swap the texture unasked — laptop-to-money v2 — Proven
- [2026-11-07] [motion] "Peak Zoom" (زوم القمة): 30-frame mountain move whose speed peak lands exactly on the key frame (a click, a cut, or a frame the user names); half before, half after, then hold — screen-ui-shots — Proven
- [2026-11-07] [motion] Moves across cuts: put the same two keys (cut−15 old pose, cut+15 new pose) on BOTH cameras so the peak lands on the cut and the shot reads continuous; join check = camera position difference 0 at every cut — screen-ui-shots — Proven
- [2026-11-07] [motion] Peak slightly BEFORE the action (≈8 frames before the click) when the user wants the frame settled on the target as the click happens — screen-ui-shots — Candidate
- [2026-11-07] [camera] Screen shots: the user frames by hand in camera view (Lock Camera to View). Read the camera transform IMMEDIATELY after "كذا" — any depsgraph refresh snaps an unkeyed camera back to its curve and the pose is lost — screen-ui-shots — Proven
- [2026-11-07] [camera] Screen tracking = follow the CURSOR arrow tip, not the playhead line; keep the user's framing/zoom/tilt and only offset the camera parallel to the screen by the cursor delta — screen-ui-shots — Proven
- [2026-11-07] [camera] Clamp tracking so the frame never leaves the monitor (half-view = dist × sensor/lens / 2); clamp only the axis that would leave, otherwise tracking "stops" mid-shot — screen-ui-shots — Proven
- [2026-11-07] [camera] Camera close to a monitor with a character/lamp in between: drive clip_start from the camera–screen distance (x − screen − 0.12 m); move props out of frame rather than letting clip_start cut them (X-ray look) — screen-ui-shots — Proven
- [2026-11-07] [setup] Cut/trim screen animations at the user's frames by re-joining ProRes clips with ffmpeg concat -c copy (no re-encode); trim from the start with trim=start_frame=N then re-encode ProRes 422 HQ only that clip — screen-ui-shots — Proven
- [2026-11-07] [quality] Screen video looks dark: a video made for the old AgX-compensation chain (LUT-baked) and a plain video need different paths; give the plain video its own Sat 1.15 → AgX curve → Emission path, switched by a Mix Shader keyed at the cut — screen-ui-shots — Proven
- [2026-11-07] [quality] EEVEE large area lights shadow from the CENTRE: a fill whose centre sat inside a fan rod gave 0 light; enable Shadow Jitter. Jitter on a light that reflects in a glossy floor sparkles → split into diffuse-only jittered + specular-only non-jittered copy — interior-eevee-match — Proven
- [2026-11-07] [quality] EEVEE motion "flicker" was camera float + motion, not render noise: freeze the scene and diff identical frames before changing samples/denoise; Jittered DOF made it 3× worse — interior-eevee-match — Proven
- [2026-11-07] [quality] Never judge quality from a compressed MP4 preview; deliver PNG frames + ProRes 4444 XQ — interior-eevee-match — Proven
- [2026-11-07] [render] EEVEE matched to Cycles in a dark interior: 88 % brightness, noise ≈ Cycles, 34 s vs 223 s per frame (RTX 3060); recipe: jitter + per-group strengths fitted by least squares + 4 fake-bounce fills + compositor OIDN — interior-eevee-match — Proven
- [2026-11-07] [process] Fix only the scene the user points at; never spread a fix to other scenes/files without asking — interior-eevee-match — Proven
- [2026-11-07] [process] Fast motion preview: Workbench FLAT + Texture colour, 50 %, no MB, movie images forced to sRGB for the preview only (correct screen colours), from a copy of the file — screen-ui-shots — Proven
- [2026-11-07] [lighting] Light white/bright heroes with their own linked lights; exclude them from scene lights. Keyframing scene-light power at the cut was not enough — laptop-to-money — Proven
- [2026-11-07] [lighting] A saturated light on a white object turns white under AgX when pushed; to get colour, lower whites, don't raise the colour — laptop-to-money — Proven
- [2026-11-07] [lighting] UI edits touch only the active light; with duplicates, set all — laptop-to-money — Proven
- [2026-11-07] [lighting] After the user moves a light, check aim error; 55° off made a 1000 W light useless — laptop-to-money — Proven
- [2026-11-07] [motion] AE Speed graph In/Out 75% = two Bezier keys with FREE handles at 75% of the segment; cut on the measured peak frame — laptop-to-money — Proven
- [2026-11-07] [motion] Separate constant drift (linear, extrapolated) from the accent curve so the object never stops — laptop-to-money — Proven
- [2026-11-07] [quality] Viewport grain ≠ render grain; judge noise on a rendered frame cropped at 100% — laptop-to-money — Proven
- [2026-11-07] [quality] "Resolution feels low" = sharpness: temporal denoise off, DOF off, small hard raking light — laptop-to-money — Proven
- [2026-11-07] [quality] Downloaded model normal maps at 1.0 sparkle under hard light; 0.15–0.5 — laptop-to-money — Proven
- [2026-11-07] [render] Measure one final-quality frame before promising a time; tables underestimated ~10× — laptop-to-money — Proven
- [2026-11-07] [setup] Starting from the user's approved scene is the biggest time saver — laptop-to-money — Proven
- [2026-11-07] [process] Don't act on garbled messages; ask — laptop-to-money — Proven
- [2026-11-07] [motion] DEFAULT for every move = mountain speed graph In 75 / Out 75 (user rule, not only turntables) — scripts/mountain_ease.py — Proven
- [2026-11-11] [render] Soft render, check the output SIZE first: Render Region + Crop with border 0.99999994 gave 1920×1079 on every frame → the editor resamples the whole picture. Turn the region off and re-render — rendering-soft-render-checklist — Proven
- [2026-11-11] [quality] EEVEE at 256 samples is already clean: compositor Denoise only smears detail (mute it); filter size 1.5 → 1.0; motion blur keyed only around the cut — rendering-soft-render-checklist — Proven
- [2026-11-11] [quality] Screen/UI image shown smaller than its size: Image Texture `Closest` in EEVEE (no mipmaps, TAA averages the texels) = +10–14 % measured detail, same noise; Cubic nearly equal; no effect on big model textures — rendering-soft-render-checklist — Proven
- [2026-11-11] [setup] Anisotropic filtering is a per-machine Preference (not in the .blend): set 16× on the render machine too, or in the background job script — rendering-soft-render-checklist — Proven
- [2026-11-11] [process] "Make it clearer, but nothing that can break it, no higher resolution" = remove blur causes and measure; no Sharpen node, no filter below 1.0 (both were tried and rolled back) — rendering-soft-render-checklist — Proven
- [2026-11-11] [render] EEVEE frame slow: time one frame in a background copy, switching ONE thing off per run (64 samples is enough, time is linear with samples). laptop-to-money: the full-frame glossy floor = ~83 % of the frame; fast GI, raytracing, the planar probe and two shadowed floor fill lights ≈ 30 % each; all light shadows ≈ 59 %; overscan, floor size and the motion-blur switch ≈ 0. Report the numbers; change render settings only with the user's OK — laptop-to-money — Proven
- [2026-12-29] [process] Copying a picture: solve lens and room from its lines first, read each surface (what does it mirror, how blurred), compare region colours by numbers after each change. By eye it looked ordinary, measured it was approved — premium-dark-showroom — Validated
- [2026-12-29] [materials] Shiny concrete = rough base + clear coat (IOR 2.0, roughness .07–.135), not a low base roughness — premium-dark-showroom — Validated
- [2026-12-29] [lighting] The floor must mirror the hero, not the lamps: soft lines linked to the hero, room light hidden from reflections — premium-dark-showroom — Validated
- [2026-12-29] [lighting] Soft edge = five nested area lights + Coat Roughness .075; one tube reads as a hard white bar — premium-dark-showroom — Validated
- [2026-12-29] [lighting] Hero black when the set is drawn as a collection instance in EEVEE: the cause was the Light Threshold (→ 0.00001) and a small shadow pool (→ 1 GB), not light linking, which is lost only for lights inside the instance (corrects an earlier note) — premium-dark-showroom — Proven
- [2026-12-29] [assets] Before blackening a car's windows, check that the headlights do not share that glass material — premium-dark-showroom — Proven
