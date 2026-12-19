# Verification and troubleshooting

## Static and source checks

Run the CLI across every generated `.maxpat`. It detects malformed JSON, duplicate JSON keys/object IDs, invalid geometry, port metadata mismatches, unresolved object IDs, invalid or out-of-range patchline indices, and nested graph defects. It optionally checks root I/O patterns for common device types. Warnings highlight missing declared port counts, duplicate cords, implicit presentation rectangles and disconnected host markers. It intentionally does not resolve externals, infer actual object ports, understand message semantics, check all attributes, or verify signal flow, latency or sound.

Review additional items that require domain knowledge: actual exact object arguments, port count/type from the installed Max help/reference, signal vs event wiring, `trigger` order, parameter default/range/units, initialization order, audio feedback, note lifetime, paths and dependencies. Treat the official docs and target runtime as decisive evidence when a patcher's stored port metadata disagrees with Max. Fix warnings or explain them when using unusual object formats.

## Host verification matrix

Use a disposable Live Set with the target Live and Max versions. Record device name, host versions, what was checked and the actual observations. A successful load confirms only that the host accepts the patch; musical tests determine behavior.

For a release claiming support across Live 12 and newer, exercise the oldest explicitly supported Live/Max pair and a current stable host. If targeting the Live 13 beta, test the requested beta separately and identify its exact build. Check feature availability against [the compatibility guide](compatibility.md); never infer runtime compatibility from the patch JSON's `appversion` metadata.

| Area | Exercise | Passing observation |
| --- | --- | --- |
| General | Edit, load, enable/disable, duplicate, reopen Max Console | No missing object, dependency or initialization messages from this device; intended output on enable. |
| Audio | Silence, impulse, known tone, stereo split, extremes, dry/wet/bypass, 44.1/48 kHz where possible | Intended gain and routing, no unexpected DC/NaN/clips, acceptable transients; deliberate latency accounted for. |
| Instrument | Note-on/off, velocity min/max, overlapping notes, repeated pitch, polyphony cap/steal | Defined voices and releases, correct pitch, bounded output; instrument silent when no voices active. |
| MIDI/clock | Play/Stop, repeated pitches/channels, zero velocity, tempo changes, locate/loop, bypass, disabled track | Correct event timing and note ownership, no stuck generated notes, expected non-note behavior. |
| Sample/FX | Empty/cancel, valid mono/stereo file, invalid file, reload, very short file, extremes, tails | Graceful handling and correct metadata; no stale buffer/position or unstable feedback. |
| UI/state | Parameters window, automation, presets, save/reopen Set, duplicate device, resize | Correct labels, range and storage; saved values restored, independent instance state. |
| LOM / MIDI Tools | Target missing/change, rack context, clip selection/empty clip, preview/apply, repeated notifications | Correct target, defined behavior with invalid state, only intended updates, no callback loop. |
| Distribution | Freeze and save, test with source/dependencies absent from search path | Required resources resolve; any user-owned samples or external requirements documented. |

Starter checks: Stereo Trim should produce equal stereo gain at the default 0.5 (approximately -6.02 dB amplitude), near silence at 0 and unity at 1 with a 20 ms transition. MIDI Through should preserve each incoming byte exposed by Live. Sine Pluck should play a sine at note pitch with velocity-scaled maximum amplitude 0.2, 5 ms attack and 180 ms decay; it intentionally retriggers one voice and ignores note-off once the envelope is started. Test these against real host I/O before declaring them runtime verified.

## Common failures

- Device will not load: confirm native AMXD saved through a matching Live template. Open editable `.maxpat` in Max, inspect errors, and verify the correct Live edition, Max version and type.
- No audio: inspect host chain/preview, then meters along the stereo route. Check load-time state, mute/voice allocation, DSP gain and correct signal inlet.
- Stuck notes: compare input/output events and MIDI channel data; audit owned-note release on parameter/transport changes and cancellation of pending schedules.
- Values jump on recall: check the initial parameter enable, UI output behavior, ordering and `live.thisdevice` reload behavior. Preserve saved values and initialize DSP via recalled controls.
- API error: check version-specific LOM class/path, object ID validity, Get/Set/Observe/Call eligibility and low-priority scheduling. Use Max Console to isolate invalid messages.
- Works locally but not on another machine: inspect frozen dependency list, case-sensitive paths, dynamic assets, licenses, external architecture and Max version compatibility.

Official sources: [Max object reference](https://docs.cycling74.com/reference/), [Max user guide](https://docs.cycling74.com/userguide/), [Max for Live freezing](https://docs.cycling74.com/userguide/m4l/live_freezing/), [Ableton Live reference manual](https://www.ableton.com/en/manual/).
