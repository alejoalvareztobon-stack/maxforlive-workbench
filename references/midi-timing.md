# MIDI, timing and Live 12 clip tools

## Track MIDI processing

Raw `midiin` → `midiout` preserves the bytes that the device receives from Live. For note-only processing, `notein` supplies pitch, velocity and channel, and `noteout` accepts corresponding information. If non-note data is expected to pass through, explicitly route it with the appropriate MIDI parser/formatter. Check Live's MIDI routing restrictions and distinguish device input from a hardware driver. Do not assume a track effect sees all hardware messages or can send arbitrary data to a port.

- Treat velocity zero as note-off. Retain the output pitch(s), channel and ownership associated with each input note-on until release, even if transpose/scale/chord parameters change. Account for repeated same pitch/channel, collisions between quantized notes, and overlapping chords.
- For owned generated notes, use a ledger (pitch, channel, scheduled release, optional source key). On stop, reset, bypass or algorithm change, release owned notes and cancel pending events. `flush`/`makenote` may cover parts of the policy; verify their exact behavior. Avoid a global all-notes-off that cuts unrelated notes unless the device's scope warrants it.
- `trigger` emits from the rightmost outlet first. Ensure velocity/channel are set before pitch triggers `noteout`. Validate pitches, velocity, channels and durations before emitting. Do not conflate MIDI integer note numbers (0–127) with frequency or Live clip times.
- Probability gates/humanizers must apply a consistent decision to note-on and matching note-off. Clamp or intentionally wrap transposition. For MPE, retain channel and expressive data according to the actual Live routing and test with an MPE-enabled track.

Docs: [midiin](https://docs.cycling74.com/reference/midiin/), [midiout](https://docs.cycling74.com/reference/midiout/), [notein](https://docs.cycling74.com/reference/notein/), [noteout](https://docs.cycling74.com/reference/noteout/), [midiparse](https://docs.cycling74.com/reference/midiparse/), [midiformat](https://docs.cycling74.com/reference/midiformat/), [makenote](https://docs.cycling74.com/reference/makenote/), [flush](https://docs.cycling74.com/reference/flush/), [trigger](https://docs.cycling74.com/reference/trigger/).

## Sequencers and arpeggiators

Choose the clock from the musical contract. `metro 16n @quantize 16n` is a useful tempo-relative tick; in M4L the default transport is Live's transport. Verify its start/stop and quantization behavior in the target host, especially during loops and locate. Use `transport` or documented host timing signals when absolute song position or sample-accurate audio timing is required. A free-running `metro 125` is appropriate for independent milliseconds, but will not follow changing BPM.

- Define reset at stop, first step timing, loop wrap, launch/relaunch, song position change and time-signature behavior. Keep song-relative or elapsed step calculation consistent with those semantics.
- Arpeggiator: maintain held notes with multiplicity and optional sustain/pedal policy; decide ascending/descending/random order, octave extension, note length, retrigger and empty-set behavior. Release/cancel previous owned notes even when the held set disappears.
- Step sequencer: keep pattern data separate from the clock and UI. At each step, read pitch, velocity, gate, probability, mute/rest and optional ratchets. Explicitly output previous note-off before reusing a note, or track overlapping ownership. Save pattern data with the device using an explicit state strategy.
- Euclidean/polyrhythmic/generative: define pattern length, rotate/reseed policy and deterministic random option when requested. Ensure an empty or zero-density pattern emits no notes. Define whether parameter changes apply immediately or at the next bar/step boundary.

Docs: [metro](https://docs.cycling74.com/reference/metro/), [transport](https://docs.cycling74.com/reference/transport/), [timepoint](https://docs.cycling74.com/reference/timepoint/), [live.step](https://docs.cycling74.com/reference/live.step/), [live.grid](https://docs.cycling74.com/reference/live.grid/).

## Clip MIDI tools (Live 12+)

Use the native MIDI Generator or Transformation template. `live.miditool.in` provides notes/context to the tool, and `live.miditool.out` submits notes as documented dictionaries. A transformation should preserve untouched note fields (including note IDs where required), and respect selection boundaries and the context supplied by Live. A generator should construct the requested notes using documented fields and avoid fabricating persistent IDs for new notes. Do not substitute a track MIDI device or arbitrarily write to a clip via LOM if the brief is about a clip tool.

Consult the target Live version's MIDI Tools guide for dictionary schemas and `live.miditool.*` messages. Typical note fields cover pitch, start time, duration, velocity, mute, probability, velocity deviation and release velocity. Use beat units for clip time, constrain values valid for the target API, keep durations positive, and retain fields unrelated to the transformation. Use the documented context for selected time range, pitch range, grid and scale. Repeated preview/apply should not unintentionally compound changes. Test empty selections, different clip lengths, nonzero selection offsets, multiple pitches at same onset, cancellation and undo.

If the host provides a context seed, incorporate it into the tool's random generation so the preview remains reproducible. In Live 13 beta, distinguish step-sequencer clips from ordinary note clips before using LOM note methods; consult the [version-specific feature gates](compatibility.md).

Docs: [Max for Live MIDI Tools](https://docs.cycling74.com/userguide/m4l/live_miditools/), [live.miditool.in](https://docs.cycling74.com/reference/live.miditool.in/), [live.miditool.out](https://docs.cycling74.com/reference/live.miditool.out/), [Ableton Live manual: Max for Live](https://www.ableton.com/en/manual/max-for-live/).
