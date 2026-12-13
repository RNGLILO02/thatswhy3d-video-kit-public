# Two dental treatments in cross-section

**C** runs 30 seconds without narration. **D** runs 60 seconds with English narration. Both are 1080 × 1920, portrait, at 30 fps. Times are elapsed seconds with the end point excluded. Transitions fit inside the listed times.

**Persistent footer in both cuts, including the first and last frames**

> Educational visualization · not medical advice

## Direction

Start with two distinct silhouettes. On the left, an angled wisdom tooth sits behind a standing molar. On the right, a different upright molar has a small dark fissure. The first story follows the space left by a removed tooth. The second follows the missing contour of a tooth that stays in place. Return to the same two views at the end. Use separate models and a clean cut at the chapter change so the filled tooth never appears to be the extracted one.

- **Anatomy.** Build original SVG cross-sections with GSAP timelines. Use rounded cusps, a thin ivory enamel shell over the crown, warm ochre dentin, a muted rose pulp chamber tapering into root canals, pale stippled bone and a continuous gum rim. Shade the cut edge and add soft contact shadows for depth. Give decay a dark amber hatch. Keep the pulp visible and undisturbed in the filling example. Draw all radiographs from these invented shapes. No patient records, faces, live surgery, exposed wounds, blood or debris.
- **Staging.** On a mist-white field, set a dark navy chapter heading at y=170–305 and center the tooth at y=790. Reserve y=1170–1460 for a still inset or timeline, y=1480–1630 for up to two lines of narration captions in D, and y=1680–1740 for the 36 px footer. Use 84 px side margins. Keep the footer fixed on opaque white. Use 64 px headings and 44 px labels. Line breaks in the tables separate simultaneous labels. An arrow marks a change of wording within a shot.
- **Motion.** Aim for calm recognition. Bring the active tool in from the upper right over 12 frames, ease across the model with GSAP `sine.inOut`, and withdraw over 8 frames. Use `power2.out` for entrances and `power2.in` for exits. Change the tool, then the tissue mask, then the label. Let a shadow follow the tool and a low-contrast background gradient drift by 6 px between chapters. No bounce, flashing light or abrupt magnification. Hold the changed contour for at least 8 frames. Use short paths under a third of the frame per move. Compress procedural time, never the disclaimer.
- **Photographs.** Use stills as stationary identification insets. Keep native proportions with contain-fit on a neutral matte. The manifest's `aspect` describes the intended layout slot or generation canvas. Wide tool sets can span two adjacent square slots. Keep the LED photo under 260 px wide. In the paper photo, point to the blue and red strips at center. Use no animated deformation of photographs.
- **Scope.** These are two possible examples. Imaging, flap elevation, sectioning, sutures, dye and bonding technique vary. Show no prescriptions, doses, instrument settings, fixed recovery promises or personalized recommendations. D02 is an equipment comparison. The optical scan depicts surface contours only. The filling chapter uses its own schematic bitewing.

## C • Silent motion study

The chapter headings **Wisdom tooth extraction** and **Cavity restoration** stay visible through C02–C07 and C08–C14 respectively. Prioritize the short captions and tool silhouettes at this speed.

| Shot | Seconds | Duration | Visual | Motion / animation | On-screen text | Asset filenames |
|---|---|---:|---|---|---|---|
| C01 | 0–2 | 2 s | Empty chair between two tooth silhouettes | Slide the chair inset down 20 px. Enlarge the angled tooth into the opening view. | Two dental treatments | `dental-chair.jpg`, `wisdom.svg`, `molar.svg` |
| C02 | 2–4 | 2 s | Lower wisdom tooth partly under gum, neighboring molar upright | A syringe icon stops outside the gum. A teal ring spreads around the site and settles. | Local anesthesia | `wisdom.svg`, `tools.svg` |
| C03 | 4–5.5 | 1.5 s | Gum edge over the back cusp | Trace a short dotted incision. Lift the gum flap on its attached edge. | Incision and gum flap | `wisdom.svg` |
| C04 | 5.5–7.5 | 2 s | Surgical handpiece inset, angled crown in profile | Move a drawn bur along a seam. Separate the two rigid pieces slightly. | Sectioning if needed | `surgical-handpiece.png`, `wisdom.svg`, `tools.svg` |
| C05 | 7.5–10 | 2.5 s | Elevator and forceps insets beneath the same section | An elevator loosens a piece. Forceps lift the pieces in sequence. Keep the adjacent tooth fixed. | Elevators loosen · forceps lift | `elevators.jpg`, `forceps.jpg`, `wisdom.svg`, `tools.svg` |
| C06 | 10–12.5 | 2.5 s | Clean socket outline with thread detail below | Sweep a clear blue rinse through the socket. Return the flap and draw two stitch loops. | Rinse the socket → Sutures if needed | `sutures.jpg`, `wisdom.svg`, `tools.svg` |
| C07 | 12.5–15 | 2.5 s | Three small socket profiles on one time axis | Reveal a muted clot shape, narrowing gum gap and later bone texture in order. Keep all milestones visible. | Healing varies<br>Days · clot / Weeks · gum / Months · bone | `wisdom.svg` |
| C08 | 15–17 | 2 s | Cut to a new upright molar, schematic bitewing and explorer inset | Align the X-ray shadow with the hatched cavity. An explorer icon indicates its surface. | Exam and X-ray | `explorer.jpg`, `molar.svg`, `tools.svg` |
| C09 | 17–19 | 2 s | Crown above a blue rubber dam | Repeat the numbing ring, then fit the dam around the crown. | Local anesthesia · rubber dam | `molar.svg`, `tools.svg` |
| C10 | 19–21 | 2 s | High-speed handpiece inset and bur at the fissure | Follow the bur with a subtraction mask confined to decayed tissue. Preserve the pulp outline. | Removing decay with a bur | `high-speed-handpiece.jpg`, `molar.svg`, `tools.svg` |
| C11 | 21–22.5 | 1.5 s | Violet detector dye and microbrush | Touch in a violet wash, then rinse. Leave the cavity profile unchanged. | Optional detector dye | `detector-dye.png`, `molar.svg`, `tools.svg` |
| C12 | 22.5–24.5 | 2 s | Paired etchant and bonding agent inset | Blue gel traces the enamel rim and clears. A brush paints a thin adhesive film, then a soft light passes. | Etch · rinse · bond | `etch-and-bond.png`, `molar.svg`, `tools.svg` |
| C13 | 24.5–26.5 | 2 s | Two ivory composite increments and LED light inset | Build from the base. Follow each layer with a soft blue beam and a settled solid edge. | Composite · cure each layer | `led-curing-light.png`, `molar.svg`, `tools.svg` |
| C14 | 26.5–28.5 | 2 s | Restored chewing surface and paper inset | Smooth and polish the cusp, release the dam, then close the opposing tooth once on blue paper. | Shape · polish · check bite | `articulating-paper.png (assets/flow, AI-generated)`, `molar.svg`, `tools.svg` |
| C15 | 28.5–30 | 1.5 s | Healed ridge at left and intact restored crown at right | Pull back to the opening pair. Hold the final contours and footer still. | Healing site · restored tooth | `wisdom.svg`, `molar.svg` |

**Total C • 30 s / 900 frames**

## D • Narrated explainer

The 132-word script averages 132 words per minute, with individual shots at 120–144 words per minute before pauses. Read conversationally. Give the images room to show a change before naming the next tool. Keep **Wisdom tooth extraction** above D03–D08 and **Cavity restoration** above D09–D16. Use the narration column in order as the recording script.

| Shot | Seconds | Duration | Visual | Motion / animation | On-screen text | Narration | Asset filenames |
|---|---|---:|---|---|---|---|---|
| D01 | 0–3 | 3 s | Empty dental chair, paired tooth silhouettes | Reveal the angled back tooth first, then the molar with a dark fissure. | Two dental treatments | How do extractions and fillings differ? | `dental-chair.jpg`, `wisdom.svg`, `molar.svg` |
| D02 | 3–7 | 4 s | Paired portrait stills of imaging unit and scanner, each with a small drawing | Highlight a root silhouette under the unit, then trace the external crown mesh under the wand. Keep both names readable. | Panoramic / CBCT unit<br>Intraoral scanner | Imaging shows the roots. An optical scanner maps tooth surfaces. | `cbct-unit.jpg`, `intraoral-scanner.jpg`, `molar.svg` |
| D03 | 7–10.5 | 3.5 s | Angled wisdom tooth behind an upright molar | Push in 8 percent. A syringe symbol cues a soft numbing field around the rear tooth. | Local anesthesia | Local anesthesia numbs the wisdom tooth area. | `wisdom.svg`, `tools.svg` |
| D04 | 10.5–13.5 | 3 s | Gum partially covering the crown | Let a dashed incision become a hinged flap. Expose the crown without showing a wound. | Small incision · gum flap | The dentist gently lifts a gum flap. | `wisdom.svg` |
| D05 | 13.5–17.5 | 4 s | Surgical handpiece photo under a magnified angled crown | A schematic bur follows a fine line. Slide the cut faces apart and pause on the gap. | Sectioning with a surgical handpiece | A surgical handpiece can divide the tooth into sections. | `surgical-handpiece.png`, `wisdom.svg`, `tools.svg` |
| D06 | 17.5–21 | 3.5 s | Both instrument families in stills beneath the section | Pivot an elevator gently, then close the forceps silhouette around each loosened piece and lift it clear. | Elevators → Forceps | Elevators loosen the pieces. Forceps lift them out. | `elevators.jpg`, `forceps.jpg`, `wisdom.svg`, `tools.svg` |
| D07 | 21–25 | 4 s | Socket in pale outline, curved suture needles below | A shallow blue stream curves through the socket and clears. The flap settles before two fine loops draw closed. | Socket irrigation → Sutures if needed | The dentist rinses the socket and may add stitches. | `sutures.jpg`, `wisdom.svg`, `tools.svg` |
| D08 | 25–29 | 4 s | Three matching section views on a timeline | Show early clot formation as a matte shape, gradual gum closure and slower bone fill. Use overlapping intervals, no countdown. | Healing varies<br>First days · clot / Weeks · gum / Months · bone | Gums heal over weeks. Bone can take months. | `wisdom.svg` |
| D09 | 29–33 | 4 s | New upright molar, drawn bitewing, explorer detail | Align the radiolucent patch with the fissure. Trace the surface gently. Label the enamel, dentin and pulp on separate leaders. | Explorer and X-ray<br>Enamel · dentin · pulp | An explorer and X-rays help the dentist assess decay. | `explorer.jpg`, `molar.svg`, `tools.svg` |
| D10 | 33–37 | 4 s | Local anesthetic cue and rubber dam around the new tooth | Fade the teal field down as a blue sheet stretches around the crown. Hold the exposed working area. | Local anesthesia → Rubber dam | After numbing, a rubber dam keeps the tooth dry. | `molar.svg`, `tools.svg` |
| D11 | 37–41 | 4 s | High-speed handpiece and separate row of burs | Align a drawn bur with the fissure. Open the enamel and progressively remove the hatched decay. Keep the inner pulp still. | High-speed handpiece and burs | A bur in a high-speed handpiece removes decayed tissue. | `high-speed-handpiece.jpg`, `burs.jpg`, `molar.svg`, `tools.svg` |
| D12 | 41–44 | 3 s | Violet dye well and microbrush | Lay down a translucent wash, rinse and pause for inspection. Avoid implying every stained spot needs removal. | Caries detector dye · optional | Detector dye can help guide the inspection. | `detector-dye.png`, `molar.svg`, `tools.svg` |
| D13 | 44–48.5 | 4.5 s | Etch dispenser at left, bonding agent at right | Sync to each verb. Blue gel outlines enamel, rinses away, then a brush coats the preparation. Briefly light-cure the adhesive in this example. | Etch and rinse → Apply bonding agent | The dentist etches and rinses the enamel, then applies adhesive. | `etch-and-bond.png`, `molar.svg`, `tools.svg` |
| D14 | 48.5–53 | 4.5 s | Composite syringes and LED wand beneath the cavity | Place an ivory increment with a shaping tool, then pass the blue beam. Repeat for the upper contour. Keep the light localized. | Composite layers · LED curing | An LED light hardens each layer of tooth-colored composite. | `composite-syringes.jpg`, `led-curing-light.png`, `molar.svg`, `tools.svg` |
| D15 | 53–55.5 | 2.5 s | Restored cusp at a shallow angle | A finishing tip refines the grooves. A polishing cup passes once. Retract the dam. | Shape and polish | The filling is shaped and polished. | `molar.svg`, `tools.svg` |
| D16 | 55.5–58 | 2.5 s | Opposing cusps and blue articulating strip, instrument tray below | Close once on the strip, reopen, slide it out and show two small contact marks. | Bite check · articulating paper | Colored paper shows where teeth touch. | `articulating-paper.png (assets/flow, AI-generated)`, `molar.svg`, `tools.svg` |
| D17 | 58–60 | 2 s | Restored tooth beside its original faint contour | Clear the marks and align the new cusp with the contour. Hold the completed crown and footer. | Restored tooth | Here’s the finished filling. | `molar.svg` |

**Total D • 60 s / 1,800 frames**

## Production handoff

- `wisdom.svg`, `molar.svg` and `tools.svg` are planned code assets. Build separate paths for the gum hinge, tooth pieces, healing states, enamel, dentin, pulp, decay, dam, adhesive, individual composite layers, instrument tips, light field and opposing cusp. Use the same coordinates for the before and after states. Drive all paths from a single seekable timeline per cut.
- [Still manifest](image-prompts.json) maps every still to its shots. Resolve filenames via `local_path`. [Reference photo table](assets/reference-photos/CREDITS.md) lists the expected file names; a supplied photo is credited from its own `<stem>.credit.json` sidecar (creator, source URL, license). Future Flow outputs belong in `assets/flow/reference/`. No generation or transfer is part of this preparation.
- The Commons search yielded no suitable photo of a generic panoramic and cone-beam unit and no clean detector dye still. The surgical handpiece candidate showed an invasive implant procedure. Prominent product branding dominated the bonding-agent close-up. The four replacement prompts cover these gaps. The generated unit is never named: use the generic caption **Panoramic / CBCT unit** and mark the image as illustrative, AI-generated.
- For D, plan a local Kokoro read and time captions to the resulting audio. Expand “X-rays” naturally and say “L-E-D.” Leave the headings separate from captions. Check final narration pace and clinical wording before rendering. Preserve attribution with both exports.
