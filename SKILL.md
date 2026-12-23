---
name: flexi-joint-design
description: Design print-in-place flexible and articulated joints for FDM 3D printing, including ball-and-socket joints, pin hinges, chain links, segmented flexi bodies, and living hinges. Use whenever the task involves designing, modeling, scripting, checking, or troubleshooting 3D printed joints, articulated or flexi models, print-in-place moving parts, clearances or tolerances between parts, or parts that fused together or won't move after printing. Use it even if the request just says "make it bendy", "make it poseable", or "it's stuck".
---

# Flexi Joint Design (FDM, print-in-place)

Design moving joints that print as one piece and move freely after a quick break-free flex. The numbers below are starting points for a typical 0.4 mm nozzle at 0.2 mm layers. Every printer differs, so calibrate with a test print before committing to a full model.

## Step 0: Tools and hard gates (do this first)

**Know how the STL will be made.** Check what is installed before designing: run `which openscad` and `python3 -c "import cadquery"` or `import build123d`, `import trimesh`, `import manifold3d`. Use a real solid-modeling tool: OpenSCAD, CadQuery, build123d, or manifold3d. Do not write STL triangles by hand or export a 2D outline, because that is how flat, open meshes get made.

**If no modeling tool is installed:** say so in the task, ask before installing one (`apt install openscad`, or `pip install cadquery --break-system-packages`), and don't pretend a model was made. Don't deliver a file you can't verify.

**Hard gates. Every STL must pass all of these before you hand it over or call a task done:**

1. Run `python3 scripts/check_stl.py <file.stl> --expect X,Y,Z` using the intended bounding box from the brief. It needs only numpy.
2. It must print `RESULT: PASS`. A flat or zero-thickness model, open edges, zero or negative volume, or NaN values are all automatic failures.
3. Paste the full output of the check into the task comment. A claim like "verified" with no output doesn't count.
4. If it fails, fix the model and re-run. Don't deliver a failing file with a note saying it might still work.
5. Every 2D shape must be extruded to a real thickness before export. If the bounding box shows 0 in any direction, the model was never made solid.
6. The check reports the number of separate shells. For print-in-place joints, that count should match the number of parts that are meant to move independently. An unexpected count means parts are fused together or accidentally separated.

The check proves the file is a valid solid. It does not prove the joint works, so the printed test coupon (Step 5) is still required.

## Step 1: Gather the print setup

Confirm or ask for these before designing. Don't assume.

- Nozzle diameter and layer height (default assumption: 0.4 mm and 0.2 mm)
- Material (PLA, PETG, TPU, ABS/ASA)
- Printer and whether it has been tuned (flow, temperature, cooling)
- Whether supports are acceptable (for print-in-place, the answer should almost always be no inside the joint)
- Target size, the load the joint must carry, and the range of motion needed
- Any existing clearance test results from this printer

If there are no test results, plan a clearance test first (see Step 5).

## Step 2: Pick the joint type

| Joint | Good for | Watch out for |
|---|---|---|
| Ball and socket | Posable figures, any-angle motion | Socket must hold the ball without fusing; needs a printable socket opening |
| Pin hinge | One-axis folding, lids, flaps | Pin strength depends on print orientation |
| Chain or link | Flexible straps, tails, bracelets | Links need clearance on all sides and enough overlap to stay captive |
| Segmented body | Snakes, dragons, fish | Many joints multiply any clearance error |
| Living hinge | Thin flexing strip in one material | Fatigue; works best in PP or TPU, poor in PLA |

Choose the simplest joint that gives the range of motion required.

## Step 3: Starting dimensions

Treat these as defaults to be calibrated, not rules.

- **Side gap between moving surfaces:** 0.3 to 0.5 mm for 0.4 mm nozzle. Start at 0.4 mm. Smaller than about 0.25 mm usually fuses on stock settings.
- **Vertical gap (above or below a moving part):** 0.2 to 0.4 mm, which is 1 to 2 layers. Match it to a multiple of the layer height so slicing doesn't round it away.
- **Ball joints:** socket radius = ball radius + clearance. The socket opening should be narrower than the ball's widest point so it stays captive, but wide enough for the range of motion. Add a slight cone or chamfer at the opening.
- **Pins and axles:** at least 3 mm diameter for PLA. Smaller pins snap. Add a 0.4 to 0.5 mm radial clearance in the hole.
- **Walls:** at least 3 perimeters, roughly 1.2 mm, around any part that bears load.
- **Fillets:** round internal corners where a pin or neck meets a body. Stress concentrates there.
- **Minimum feature size:** nothing thinner than 2 nozzle widths (about 0.8 mm) unless it's meant to flex.

## Step 4: Design rules for printability

1. **No supports inside the joint.** Keep every surface above the gap at 45 degrees or steeper from vertical, or bridge it over a short span. Use teardrop or diamond-shaped holes instead of round ones for horizontal axes.
2. **Chamfer the bottom edges** of moving parts on the build plate (about 0.4 to 0.6 mm). The first layer spreads wider than designed, and a chamfer stops it from welding parts together.
3. **Orient the model for strength and clean gaps.** Layer lines are the weak direction. Load a pin or neck across layers and it will snap. Orient the hinge so the pin axis runs in the XY plane when possible, or print a sturdy pin separately.
4. **Keep gaps uniform and even.** Gaps that taper or vary will fuse at their narrowest point.
5. **Give space for movement.** Check the swing arc so parts don't collide before the intended range of motion. Add stops on purpose where you want to limit travel.
6. **Avoid long thin overhangs** above gaps. They sag into the gap and weld.
7. **Keep seams away from moving faces** (set the seam to a hidden or rear spot) so blobs don't sit in the clearance.
8. **Parametrize the clearance.** If you model in code (OpenSCAD, CadQuery, build123d), expose clearance, layer height, and nozzle width as named variables so you can retune in one place.

## Step 5: Test before the full print

Always print a small clearance coupon first. Build it to this spec:

- **Solid and flat on the bed.** Every part has real thickness, at least 3 mm, and passes `check_stl.py`. A coupon that is a 2D outline is a failed coupon.
- **5 joints**, each the same design as the real joint, with clearances of 0.25, 0.30, 0.35, 0.40, and 0.45 mm. Use the same joint type, size, and print orientation as the final model.
- **Labeled** with the clearance value, embossed or engraved at least 0.6 mm deep, or with a different number of notches for each size if text is too small to print reliably.
- **Small and fast:** under about 60 mm on a side, so it prints in well under an hour.
- **Separate shells** for the parts of each joint, so the check reports the expected shell count.
- **One coupon per printer and material.** Test the Bambu Lab P2S and the Voron 2.4 separately in the PETG you will sell.

After printing, flex each joint by hand. Pick the tightest one that breaks free cleanly and moves smoothly. Record the printer, material, nozzle, layer height, and winning clearance in the task and in the memory files, and reuse it. Don't design a full flexi model before this result exists, unless the owner explicitly says to use the default.

## Step 6: Slicer settings that help

- Slower speeds on outer walls and first layers (about 30 to 40 mm/s outer walls)
- Good part cooling, especially on bridges and small features (PLA)
- Slightly lower temperature to reduce stringing and oozing into gaps
- Enable retraction and avoid travel moves across gaps where possible
- Turn off ironing and "thin wall" fill that might close gaps
- Use "avoid crossing perimeters" and a consistent seam position
- No brim in the joint area; if a brim is needed, make sure it won't connect moving parts

PETG strings and sticks more than PLA, so use larger gaps with it (add roughly 0.05 to 0.1 mm). TPU needs very slow, direct-drive printing and different gap rules. Check material-specific notes before designing for it.

## Step 7: After printing

1. Remove from the bed carefully so you don't stress the joints.
2. Flex each joint gently back and forth to break the thin layer bonds. Don't force it. A drop of mineral oil or lubricant can help.
3. Check that every joint moves through its full range.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Joint won't move at all | Gap too small, over-extrusion, elephant's foot | Raise clearance by 0.05 to 0.1 mm, calibrate flow, add bottom chamfer |
| Moves only at one spot | Uneven gap or sagging overhang | Check the model for tapered gaps; adjust overhang angles |
| Joint is loose or rattles | Gap too large | Reduce clearance, or add a detent or friction bump |
| Pin snaps | Layer lines run across the pin | Rotate orientation, thicken the pin, add a fillet |
| Strings across the gap | Retraction or temperature issues | Lower temp, tune retraction, dry the filament |
| Ball pops out of the socket | Socket opening too wide | Narrow the opening or deepen the socket |
| Bottom of parts welded | First layer squish | Chamfer bottom edges, raise Z offset slightly |

## Output format

When delivering a design, provide:
1. The assumed print setup and any open questions
2. The chosen joint type and why
3. The dimensions used, with each clearance named and sourced (default or measured)
4. The model file(s): STL for printing, and the script or source file when the model was generated in code, plus the pasted output of `check_stl.py`
5. Recommended print orientation and slicer settings
6. A test-coupon file or description if the printer hasn't been calibrated
7. Known risks and what to adjust first if the joint fuses or is loose

The deliverable is not complete until:
- `check_stl.py` printed `RESULT: PASS` and its full output is pasted in the task
- The bounding box matches the brief
- The shell count matches the number of independently moving parts
- The owner has been asked to look at the slicer's layer preview to confirm gaps are visible on every layer where they should be

Never mark a task done on a file that failed the check, or that wasn't checked.
