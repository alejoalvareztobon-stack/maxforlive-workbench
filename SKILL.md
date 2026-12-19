---
name: maxforlive-workbench
description: Build, repair, review, and package original Max for Live devices for Ableton Live 12 and newer using the target Max version. Use for .maxpat and .amxd devices, synthesizers, samplers, granular instruments, drum machines, MIDI effects, arpeggiators, sequencers, audio effects, Live Object Model automation, device UI, and MIDI Generators and Transformations. Includes a Max 9-first Python patch-builder, editable scaffolds, legacy compatibility and structural verification.
license: MIT
metadata:
  version: "1.1.0"
---

# Max for Live Workbench

Build the smallest complete device that meets the musical brief, with editable source, predictable musical behavior, and a reproducible route into Live.

## 1. Establish the target

- Determine the device type, Live/Max version, OS, available Max license, and required packages from the request or local environment. When unspecified, target the current stable Ableton Live release and its bundled Max version (Max 9 for modern Live 12). Check [compatibility and release sources](references/compatibility.md) for version-sensitive features. If the user targets early Live 12 with Max 8.6, choose compatible objects and legacy JS. Ask only about choices that materially affect the result. State the assumed version and verify newer features against the host.
- Separate track devices (Audio Effect, MIDI Effect, Instrument) from Live 12 clip MIDI Tools (Generator, Transformation). Use the corresponding native device template. Read [device lifecycle](references/device-lifecycle.md) for source and AMXD handling.
- Identify musical behavior: signal or event flow, ranges and units, defaults, stereo behavior, note lifetime, timing, state recall, expected latency and dependencies. Preserve existing features and parameter identifiers when repairing a device.

## 2. Choose the implementation

Read only the relevant references, then inspect the linked official object documentation or the target Max help patches for exact ports, syntax, and version support.

| Work | Reference |
| --- | --- |
| Synths, drums, samplers, granular, audio FX, modulation | [Audio and DSP](references/audio-dsp.md) |
| MIDI effects, arps, sequencers, clip tools | [MIDI and timing](references/midi-timing.md) |
| Parameters, UI, state, Live API / LOM | [Live integration](references/live-integration.md) |
| New/modified source, AMXD creation, distribution, compatibility | [Device lifecycle](references/device-lifecycle.md) |
| Host version targets, newer Live releases, Max engine and API availability | [Compatibility and version checks](references/compatibility.md) |
| Test plan and failure diagnosis | [Verification](references/verification.md) |

Prefer built-in Max objects when they cover the need. On Max 9 use `v8`/`v8ui` for new JavaScript when code is justified. Choose gen~, RNBO or externals when justified by the algorithm and available authorization. Check license and host-version limitations before relying on them. Keep DSP at signal rate and musical note events under a deliberate scheduling policy. Use explicit `trigger` for ordering and instance-local names for buffers, sends, and receives.

## 3. Author editable source

Use `scripts/patcher.py` with Python 3.10+ (standard library only), or hand-author/edit Max JSON. Examples below use `SKILL_DIR` as the installed skill directory; replace it with the actual path and quote paths containing spaces.

```sh
python SKILL_DIR/scripts/patcher.py new audio-effect StereoTrim.maxpat
python SKILL_DIR/scripts/patcher.py new midi-effect MidiThrough.maxpat
python SKILL_DIR/scripts/patcher.py new instrument SinePluck.maxpat
python SKILL_DIR/scripts/patcher.py new audio-effect LegacyTrim.maxpat --max-version 8.6.2
python SKILL_DIR/scripts/patcher.py validate StereoTrim.maxpat --kind audio-effect
```

The three scaffolds are stereo trim, raw MIDI passthrough and a velocity-sensitive monophonic percussive sine instrument. Editable copies are in `assets/starters/` for use without Python. Extend them to implement the real brief. The `Patch` class can be imported from `scripts/patcher.py` to generate custom graphs; see [device lifecycle](references/device-lifecycle.md). Include all supporting abstractions, scripts and assets as necessary. Do not overwrite the original device unless requested.

- Use stable object IDs and parameter names. Set accurate `numinlets`, `numoutlets`, `outlettype`, `patching_rect`, and zero-based patchline endpoint indices. Keep labels, wiring and presentation easy to inspect.
- For effects, support the intended channels and dry/wet behavior. For MIDI, account for note-offs, repeated notes, channel policy, transport stop and bypass. For instruments, bound voices and gain. Add initialization/reset paths without overriding saved parameter values.
- Report external dependencies, minimum versions, and any expected runtime-only file selection. Keep source `.maxpat` and the native `.amxd` deliverable distinct.

## 4. Validate, integrate, and test

1. Run the structural validator on every `.maxpat` (including abstractions, using `--kind` for the device root). Fix errors and inspect warnings. The validator knows graph structure and selected host I/O markers; verify actual object availability, arguments, signal routing and DSP separately.
2. Load the appropriate blank device in Live, edit in Max, transfer patch content while keeping the native device type, then save an `.amxd` through the host. Set the native device's minimum Live and Max version in the Patcher Inspector to match the actual required features. Keep the patcher source. Use an existing native device's Save As workflow for edits. See the [integration procedure](references/device-lifecycle.md).
3. If a suitable host is available and the requested scope allows, exercise the device in a disposable Live Set, checking Max Console, musical behavior, state recall and multiple instances. Use the [verification matrix](references/verification.md). If the host is unavailable, deliver the source and identify exactly what remains untested.
4. Freeze and save in Max for distribution when useful, and test the frozen device in a clean dependency context. Never create an AMXD by renaming JSON or writing an assumed binary header.

## 5. Deliver

Provide the requested files and a short device-specific usage note with type, parameter meanings/defaults, compatible host, dependencies, installation steps, and verification status (static, host-loaded, or musically tested). If an AMXD was saved by Max/Live, identify it as such. For a source-only delivery, explain how to open the matching device template and save the native format. Avoid promising live readiness based on JSON validity alone.
