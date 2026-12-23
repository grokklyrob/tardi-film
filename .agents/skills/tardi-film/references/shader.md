# Building the reactive shader

The object has a **fixed physical origin, a free body, a changing surface and a history**. Keep those controls separate. A good test is to mute the film and see whether the silhouette still expresses the rhythm, then hide the effect and see whether the actor's performance still makes sense. A glint alone cannot supply weight.

For a working example, see [Halation](../../../../tardi/halation.glsl) and [the recipe format](../../../../docs/recipe.md). The more elaborate studies below describe how Soft Fault was built. Its custom tracking and renderers are separate from the three included presets. Scale lengths to the photographed ear or prop and delays to the score.

## 1. Recover the set and pin the root

1. Work from the cleanest pre-encode moving plate. Collect a clean background, the object to remove, foreground mattes, physical anchor, outgoing tangent, tip, camera transforms and visibility for each shot. Inspect the empty repair in motion before lighting anything.
2. Separate the thick, low-frequency cord from thin crossing strands by orientation, width and continuity. Reconstruct interrupted straight rays from both sides, borrowing from registered adjacent frames where necessary. Check for dark fragments, white bites in skin, repeated texture and crawling repairs.
3. Track an anatomical landmark on an **effect-free** plate. In Soft Fault the red channel isolated dark skin from the crimson threads. Match a small normalized patch from the lower lobe, refine the maximum to subpixel position, update with a temporal median template and measure the edge along its normal. Use forward/backward flow as a consistency check. Correct isolated bad observations, then lightly smooth within shots. Keep raw and fitted tracks. A filter on the swinging cord will still chase the wrong point.
4. Convert landmarks through every crop, warp and zoom. Source pixels in this project start at center (0,0), with y down. Account for the half-pixel offset at the GPU boundary exactly once. At 720 × 1280 the stem starts about 2.3 px behind the rim, holds its first 8 px, then uses a Hermite bend to meet position and tangent about 77 px down. Taper the bundle into the pin. Add a small occlusion shadow and a reflected seam.
5. A hidden origin can still have a visible tip. Carry the hidden trajectory between sightings and let jaw, cloth or swelling cover it. If the entire object is outside the crop, suppress geometry, light spill and reflections. Check the first and last visible frame. Respect a deliberate offscreen shot.
6. Review a moving crop locked to the same **skin** coordinates on both versions. For a measurable stem, estimate its lateral center 3–8 px below the rim from the color difference against the corresponding clean plate. Use a wide measurement window. Report largest consecutive residual step, spread and missing observations. Exclude genuine defocus with an explicit reason. Measurement never substitutes for looking at the joint.

## 2. Build a musical control surface

Use `uv run tardi drive music.wav -o work/levels.csv --hits 0 24 48` with your own cue indices for a new piece, or the exact shot’s score for a restoration. Create the output folder first. Track real events on the master. Inspect the fast envelope against the waveform and listen for consonants and decays. Calibrate by passage, preserve quiet intervals and cap noisy spikes.

| Input | First-order movement | Secondary detail |
| --- | --- | --- |
| Low kick, 30–85 Hz | Pull down, compress or change topology | Weighted recoil, narrowing under stretch |
| Voice and mids, 370–2,400 Hz | Bend, open, compress, or resist | Shaft tension, slower traveling return |
| Clicks and highs, 3,600–11,500 Hz | Partial twist, short kink or release | Edge glint, tip curl, small delayed taps |
| Head acceleration | Inertia relative to the moving lobe | Torsion traveling from the neck to the free end |
| Physical scenery | Follow the rising cloth or changing cheek boundary | Red underside reflection, shadow and local compression |

For a short impulse use a rapid attack and a slower release. One tested envelope uses elapsed time in 24 fps units, a 0.48-frame attack, a one-frame shoulder and a 3.25-frame decay. For weighted motion integrate damped springs at a fixed substep, feed anchor acceleration and individual attacks, and interpolate at shutter times. The hybrid solved at 1,200 Hz. Keep the audio clock running through cuts but reset implausible cross-cut inertia. Lock the first station, delay the tip and let the return wave die out. Use small site-specific delays and phases, not independent frame noise.

## 3. Give one object a sequence of materials

Parameterize by normalized material length, with stable strand IDs, centerline, radius, twist, transverse frame and optional aperture. Resample shapes to corresponding stations before changing topology. Render lit geometry on the plate. Use supersampling for fine edges and several shutter samples for fast motion. Render each side of a cut separately.

- **Liquid crystal.** Integrate a clothoid by its heading along length, subtract endpoint drift and restore the tracked root and tip. Draw a tapered outer pair and an off-center inner pair. Refract the moving background, shift the thin-film colors and roll hard edges into a pale highlight. In Soft Fault the key color is Naples Yellow `#FBE6A0`. The initial groove glint has a three-frame echo on the second edge. Retire that behavior as the material changes.
- **Hybrid gold.** Soft Fault combined the narrow folded casing of one design with the polished hollow metal and symbols of another. Use the photographed plate for reflected surroundings plus a bright card, narrow strip, dark flag and horizon. Curvature and roughness move the specular line. For a convincing change across a camera cut, match apparent width, preserve transmission across the cut, bring the rims in first and absorb blue progressively. A hard jump in alpha or width reads as a swap. Drive the body and the remaining transparent pane with the same guide.
- **Cavity.** Open a seam inside the existing width. Confine fixed star points to the lining. Place the symbol in local space with visibility and depth tests. Illuminate the lips and occlude the symbol when the seam closes. Avoid duplicate symbols in secondary reflections. The cross and rotating Earth each occurred once.
- **Living contours.** Fold a zigzag out of the centerline. Relax the bends locally to grow paired tapered barbs. Offset left/right phases and delay each foot behind its knuckle. Fold them into a deltoid along the same spine. A useful deltoid is proportional to (2 sin u − sin 2u, 3 − 2 cos u − cos 2u). A short radio trace can interrupt a narrow line near its midpoint on measured attacks. Test the silhouette separately from shading.
- **Pleats and Viviani.** Measure the cloth edge across a band of the clean image. Narrow, lift and incline the metal pleats as the cloth rises. Reopen on the retreat and reflect crimson only on the lower facets. For a loop in space use (cos² u, sin u cos u, sin u), rotate in 3D, project, and sort the crossing by depth. It lies on a unit sphere and a radius-½ cylinder. Keep size and dwell independent. Seven whole exposures at 24 fps fit a 0.33 s limit.
- **Convex chrome blade.** Fuse the loop into a single tapered wedge. Build the airbrushed look with a dark equator, cool soft reflections, sharp white line and a warm gold bevel. Drive the edge and lag from head rotation. Let the return overshoot once and damp out. Carry some of the cool reflection onto the strands.

## 4. Make touch read

Lay out contact sites over a moving chart bounded by the lower lid, nose wing, silhouette and jaw. Recover the jaw separately where dark skin meets dark neck. Use short-range flow with a reverse check, regularized to the chart where reflections move. The inferred surface is a visual estimate. Check against the clean frames during maximum inflation and contraction.

For each feeler store a stable ID, site, approach start, touchdown, unseat and free time. Give the site, shaft and tip different motion.

- Release a few scouts while others still hang. Route the bend around the cheek tangent and lift the free end over the rim. Distribute arrivals among the underside, outside, upper cheek, center and nose side. Vary the curl and route. Keep the iris and speech clear.
- Smooth only the airborne length. During a hold, pin the terminal pad to its tracked skin coordinate. Let the shaft flex and absorb local motion, with occasional individual retests. A single global visibility fade can make 32 staggered contacts appear simultaneous.
- Carry front visibility, height and pressure per station. Cast a broad, offset shadow under a raised shaft. Converge it to a tighter contact shadow and small warm return at the rounded pad. Let the pad lead the eye without turning it into a flashing dot.
- Keep the chart alive during deflation. Separate loss of pressure, physical withdrawal and rejoining the hanging bundle. If a reference frame specifies when to **begin** leaving, do not use it as the last dangling frame. Verify contact placement, simultaneous seats and the rate at which visible foreground accumulates.

## 5. Bring the fibers to the lens

Prototype the ending on a clean copy while preserving the body edit. Use a spatial path, transport the cross section along its tangent, keep fiber IDs stable and progressively resolve guide bundles into fine cores. Match position and velocity at the handoff. Drive apparent size by camera depth. Give individual fibers a little difference in arrival depth, shift focus from face to tips, protect the hand silhouette through the snap and retain enough shutter detail to see the glass.

Soft Fault used 1,680 optical cores and a procedural lenslet field that samples the moving portrait. It is an art-directed optical impression. Fit the outgoing threads to that same path before the focus transfer. A transparent crossfade between two independently swinging objects creates a double shaft.

## 6. Diagnose in layers

Check the clean plate, unlit silhouette, contact, material, composite and encoded result in that order. A stationary mark usually belongs to the repair. A hopping root belongs to tracking or coordinate conversion. A one-frame turn may be angular aliasing or a shutter that spans a cut. A floating symbol often comes from masking only the primary geometry. A harsh material switch can survive a longer dissolve if the width or transmission still jumps. Save the smallest study that isolates the failure, revise and verify in the whole film.
