# Audio and DSP design

## Shared processing constraints

- Use host I/O with `plugin~` and `plugout~` for audio FX; instruments generate output into `plugout~`. Include both stereo paths and define any mono conversion. Default to unity dry path for effects, silence for newly loaded instruments, and conservative gain. Do not assume sharing audio between separate M4L devices via named sends is supported.
- Keep audio-rate computation in MSP or suitable DSP engines. Use the control scheduler for UI/events. Smooth discontinuous amp, mix and cutoff changes (e.g. `pack 0. 20` → `line~`, or use a suitable smoothing filter). Parameter mapping, automation and preset changes should traverse the same range/ramp path.
- Account for Nyquist, sample rate, signal vectors, internal feedback, denormal/NaN behavior and latency where relevant. Clamp controls in meaningful units and bound feedback below instability for the particular algorithm. Test impulses, silence, maximum settings, rapid automation and non-default rates.
- Use per-device names such as `---sample` for named M4L buffers and buses. `#0` is useful for per-patcher/abstraction instance names; keep shared polyphonic voice resources explicitly scoped. Watch for global `dict`, buffer and send names in multi-instance tests.

## Instruments and synthesis

| Design | Core route | Details to decide |
| --- | --- | --- |
| Subtractive | MIDI pitch → `mtof` → oscillator → filter → envelope multiplier → output | Waveforms, note priority, resonance, modulation and voice limit. Use suitable bandlimited oscillator objects when available. |
| FM/PM | Modulator oscillator → frequency/phase input of carrier → amp envelope | Distinguish modulation in Hz from phase units; constrain ratios/index and aliasing. |
| Additive | Bank of sinusoidal oscillators → weighted sum → envelope | Normalize partial amplitudes; skip or limit ultrasonic partials. |
| Wavetable | Phase ramp → appropriately interpolated table lookup → amplitude | Validate buffer dimensions, phase range, wrap, and mipmapping or other anti-aliasing approach where needed. |
| Drum voices | Trigger → oscillator/noise/sample and finite envelope → mixer | Tune pitch transient/decay, velocity curve, levels and open/closed hat chokes. |

Mono pitched synths need a defined note-priority/release policy for overlapping notes and may need a held-note stack. For polyphony, use `poly~` with a voice patch containing `in`, `in~`, `out`, `out~` and `thispoly~` as required. Decide how note-on allocates a voice, note-off reaches the matching voice, a releasing voice stays allocated, and stealing resets old state. Test note repetitions, zero velocity, full voice capacity, release tails and duplicate note-offs. The built-in `instrument` scaffold implements deliberately simpler one-shot mono behavior: velocity-scaled amplitude ramps, fixed duration and immediate retrigger, so it does not require a held-note stack.

Docs: [poly~](https://docs.cycling74.com/reference/poly~/), [thispoly~](https://docs.cycling74.com/reference/thispoly~/), [poly](https://docs.cycling74.com/reference/poly/), [cycle~](https://docs.cycling74.com/reference/cycle~/), [adsr~](https://docs.cycling74.com/reference/adsr~/), [line~](https://docs.cycling74.com/reference/line~/), [mtof](https://docs.cycling74.com/reference/mtof/).

## Sample players, drums and granular processing

1. Use `buffer~` for sample storage, `info~` for bounds/channel/sample-rate metadata, and `groove~` for variable-rate loop playback or `play~` for position-controlled playback. `groove~` playback speed and loop positions are different quantities. Verify units, channel counts and the exact start/stop messages from the object documentation. Wait for buffer load completion before updating positions or allowing playback.
2. A folder picker can populate buffers using `polybuffer~` or an explicit indexed list. Handle cancellation, empty directories, unsupported samples, loading failures, and platform paths. Do not assume fixed file lengths. Limit memory and voice count; avoid scanning directories in the DSP graph.
3. For granular synthesis, select bounded grain duration, starting position, rate, density and window. A grain voice reads a bounded buffer position and multiplies by a window (Hann is a useful starting choice). Use `poly~` for simultaneous grains, track busy state until a grain finishes, and drop or steal when exhausted. Maintain consistent loudness across density changes. Test boundaries for forward/reverse rate, short samples and long grains; define clamp, wrap or silence policy.
4. Live-input granularization is an audio effect. Write into an instance-local circular buffer (`record~` or an explicit DSP ring), constrain read positions relative to the write head, and crossfade boundaries. Buffer resize/sample-rate changes must reset indices safely. Define dry path and processing latency.
5. Time stretch may use `groove~`'s documented timestretch options or a custom overlap-add/granular/pfft~ design. Choose based on signal type, quality, CPU and license. `pfft~` requires a valid FFT subpatch and correct overlap/window reconstruction. Avoid calling arbitrary spectral processing a convolution or pitch shifter without implementing the corresponding algorithm.

Docs: [buffer~](https://docs.cycling74.com/reference/buffer~/), [info~](https://docs.cycling74.com/reference/info~/), [groove~](https://docs.cycling74.com/reference/groove~/), [play~](https://docs.cycling74.com/reference/play~/), [polybuffer~](https://docs.cycling74.com/reference/polybuffer~/), [record~](https://docs.cycling74.com/reference/record~/), [pfft~](https://docs.cycling74.com/reference/pfft~/).

## Audio effect architectures

| Effect | Proposed building blocks | Specific checks |
| --- | --- | --- |
| Trim / saturation / distortion | Smoothed gain, `clip~` or documented shaping function, output gain, mix | DC, aliasing, bypass level, peak/headroom. Oversample if needed and supported. |
| Filter / EQ | `svf~`, `lores~` or `biquad~` with documented coefficients | Hz and Q/resonance ranges, stable coefficient changes, neutral settings. |
| Delay / echo | `tapin~` / `tapout~`, feedback multiply, separate dry/wet mix | Buffer duration vs nominal delay, ms vs samples, stable feedback, continuity at tempo changes. |
| Chorus/flanger | Modulated delay plus smoothed mix | Legal delay bounds, interpolation, phase, stereo correlation. |
| Reverb | Verified installed reverb object or delay-network design with diffusion | Tails, damping, impulse response, feedback extremes, CPU. |
| Compressor / gate | Peak/RMS detector, attack/release, threshold/ratio gain computation | dB conversion, knee, makeup, detector latency/sidechain. If lookahead, test host delay compensation. |
| Bitcrusher | Sample-and-hold decimation and quantization with explicit depth | Rate relative to sample rate, clipping, DC and aliasing as intended. |

Check object references for exact signal/message inlets and units. In particular, `delay~` uses sample-based delay arguments; `tapin~` / `tapout~` use milliseconds. A time-domain algorithm and an FFT-based algorithm have different latency and reconstruction requirements. For tempo-synced delay, convert musical division to milliseconds from current tempo, or use an object’s documented tempo-relative syntax.

Docs: [plugin~](https://docs.cycling74.com/reference/plugin~/), [plugout~](https://docs.cycling74.com/reference/plugout~/), [delay~](https://docs.cycling74.com/reference/delay~/), [tapin~](https://docs.cycling74.com/reference/tapin~/), [tapout~](https://docs.cycling74.com/reference/tapout~/), [biquad~](https://docs.cycling74.com/reference/biquad~/), [filtercoeff~](https://docs.cycling74.com/reference/filtercoeff~/), [Max for Live audio effects](https://docs.cycling74.com/userguide/m4l/live_audiodevices/).
