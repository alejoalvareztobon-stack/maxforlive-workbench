# Compatibility and version checks

## Version policy

Workbench targets Ableton Live 12 and later. Prefer the latest stable Live release with its bundled Max and the matching official object/LOM references. When a user requests compatibility with older minor releases or the current beta, honor that explicit target. Verify its exact capabilities and license before selecting objects or API operations. Keep reusable algorithms portable when practical.

This release's compatibility snapshot was checked on 19 December 2026:

| Target | Bundled Max examples | Workbench approach |
| --- | --- | --- |
| Live 12.0–12.1 | Max 8.6.x | Use compatible stock objects, legacy `js`/`jsui`, and the version-specific MIDI Tool/LOM contract. Generate sources with `--max-version 8.6.0` or the actual installed 8.6.x version. |
| Live 12.2–12.3 | Max 9.0.x | Prefer Max 9 objects and `v8`/`v8ui` for new JavaScript; check release-specific bug fixes and API additions. |
| Live 12.4.17 (stable baseline) | Max 9.1.5 | Default development target as of this snapshot; use stock Max 9 features and verify exact API/parameter support. |
| Live 13.0b32 (public beta) | Max 9.2.2 | Opt-in, version-specific testing. Consult beta release notes for new clip types, API, mappings and UI behavior before enabling beta-specific functionality. |
| Future stable Live releases | Check current official release notes | Reconfirm the shipped Max, supported APIs and changed behavior; update the target and tests accordingly. |

The tool's default patch serialization is Max 9.0.0 for broad Max 9 source compatibility. Exact installed versions can be specified via `--max-version`, e.g. `9.1.5`, or `--max-major 8|9`. This field describes the generated JSON format, independent of the device's minimum Live/Max requirements. Set the real minimum requirements in Max's Patcher Inspector when saving an AMXD. The stock example graphs use objects that predate Max 9, so their Max 8 counterparts are available via the generator. Confirm loading and behavior on each supported host before advertising compatibility.

Current stable Live 12.4.17 and standalone Max 9.2.2 are different release tracks; replacing Live's bundled Max is unnecessary for an ordinary device. Users can explicitly select a supported separate Max installation in Live if a newer feature warrants it. Live Suite includes Max for Live authoring; Live Standard requires Max for Live access as an add-on. Check licensing and feature entitlement for other editions and standalone authoring.

Official version sources to recheck for every version-sensitive task:

- [Ableton stable Live 12 release notes](https://www.ableton.com/en/release-notes/live-12/), [Live 13 announcement](https://www.ableton.com/en/blog/live-13-is-coming), [Live 13 beta notes](https://www.ableton.com/en/release-notes/live-13-beta/).
- [Recommended Max versions](https://help.ableton.com/hc/en-us/articles/209772305-Recommended-Max-versions), [bundled Max](https://help.ableton.com/hc/en-us/articles/360000036850-Max-for-Live-bundled-in-Live), [separate Max installation](https://help.ableton.com/hc/en-us/articles/209070309-Using-a-separate-Max-for-Live-installation).
- [Cycling '74 Max release history](https://cycling74.com/releases/max), [Max 9 documentation](https://docs.cycling74.com/userguide/), [Max 8 reference](https://docs.cycling74.com/legacy/max8/), [Live Object Model](https://docs.cycling74.com/apiref/lom/), [Max JavaScript API](https://docs.cycling74.com/apiref/js/).
- [Ableton guide to declaring minimum versions](https://help.ableton.com/hc/en-us/articles/4406321223186-Supporting-older-Live-versions-with-your-Max-for-Live-device), [Max for Live licensing](https://help.ableton.com/hc/en-us/articles/206407124-Buying-Max-for-Live), [authoring limitations](https://docs.cycling74.com/userguide/m4l/live_limitations/).

## Feature gates that affect real devices

- Clip MIDI Tools exist from Live 12.0. Their note/context dictionaries evolve: use the target's actual object help. For example, newer Live 12 releases provide a `seed` in MIDI Tool context; use it for reproducible randomness when available.
- Live 12.4.15 introduced additional Clip scale properties in the LOM. Code depending on `root_note`, `scale_name`, `scale_mode`, or `scale_intervals` must check their availability when targeting earlier versions.
- Live 13 beta introduces a distinct step-sequencer clip type. For beta tasks, check the documented `midi_clip_type` property and use APIs supported by that clip type. Conventional MIDI note methods can be unavailable for step-sequencer clips. Surface unsupported operations instead of mutating a different clip or interpreting absent notes as an empty editable clip.
- Max 9.2.2 adds `@reportid` on `live.remote~`/`live.modulate~` for mapping changes. The object reference specifies that the host-side notification is effective from Live 13, so installing a newer Max in Live 12 alone does not enable it. Implement the desired fallback using the supported target API or require the newer Live and Max explicitly. See [live.modulate~](https://docs.cycling74.com/reference/live.modulate~/).
- For modern Live UI use supported native Live controls, theme-aware styling and Presentation. The Live 13 beta changes UI and parameter behavior; test parameter recall, automation, mapping and inactive-device behavior in that version rather than assuming unchanged semantics.

For each delivered device, record exact tested Live/Max/OS, intended minimum version, and compatibility features still requiring host tests. Future compatibility claims require evidence from the then-current releases.
