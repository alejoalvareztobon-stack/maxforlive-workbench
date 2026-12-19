# Device lifecycle and compatibility

## Choose a native host slot

| Device | Conventional root I/O | Native context |
| --- | --- | --- |
| Audio effect | `plugin~` → stereo processing → `plugout~` | Max Audio Effect, audio/MIDI track after instrument |
| MIDI effect | `midiin` / `notein` → logic → `midiout` / `noteout` | Max MIDI Effect, upstream of instrument |
| Instrument | MIDI input → synthesis/sample playback → `plugout~` | Max Instrument, MIDI track |
| MIDI generator/transformation | `live.miditool.in` (as required) → dictionary logic → `live.miditool.out` | Live 12 MIDI clip tool template of corresponding type |

An API-driven or generative device can legitimately omit conventional input. The CLI's optional `--kind` assumes conventional root-level I/O (the MIDI Tool check permits a generator without input). Omit the flag for unconventional graphs and verify their intended host slot manually. MIDI Tool templates are separate from track MIDI effects.

The bundled Max version can vary with Live release and preferences. [Compatibility and version checks](compatibility.md) tracks the release baseline and version gates. Inspect the actual Max version in the target Live environment; use the legacy Max 8 docs for an older target. Max 9 JavaScript `v8`/`v8ui` are distinct from legacy `js`/`jsui`. A Max for Live-only license restricts authoring certain Gen, MC and Jitter features; a working prebuilt device and an authoring license have different capabilities. RNBO and external packages have their own availability requirements. Verify these before selecting them. Default to stock objects if the design can be implemented with them.

Official sources: [Max for Live overview](https://docs.cycling74.com/userguide/m4l/_m4l_overview/), [audio effects and timing](https://docs.cycling74.com/userguide/m4l/live_audiodevices/), [MIDI effects](https://docs.cycling74.com/userguide/m4l/live_midieffects/), [MIDI Tools](https://docs.cycling74.com/userguide/m4l/live_miditools/), [license limitations](https://docs.cycling74.com/userguide/m4l/live_limitations/), [Max 8 documentation](https://docs.cycling74.com/legacy/max8/).

## Build source with the Python helper

`patcher.py new KIND FILE.maxpat` writes one complete independent patch with Max 9.0.0 serialization metadata. Select `--max-major 8|9` or `--max-version 8.6.2` / `--max-version 9.1.5` to set a specific target version. These options set the serialization metadata; they do not translate objects or prove compatibility. By default the command refuses to overwrite files. `--force` must be explicit.

To construct a custom source, import from the installed `scripts` directory. This complete example creates a fixed unity stereo route. Its purpose is to demonstrate the builder API; enrich it with the requested processing and UI.

```python
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(r"SKILL_DIR") / "scripts"))
from patcher import Patch, validate

p = Patch(max_major=9, max_minor=1, max_revision=5)
src = p.obj(1, "plugin~", [30, 60, 65, 22], 2, ["signal", "signal"])
dst = p.obj(2, "plugout~", [30, 180, 70, 22], 2, ["signal", "signal"])
p.connect(src, 0, dst, 0)
p.connect(src, 1, dst, 1)
p.comment(3, "Unity", [30, 15, 100, 22], [10, 10, 100, 22])
document = p.document()
errors, warnings = validate(document, "audio-effect")
if errors or warnings:
    raise ValueError(errors + warnings)
with Path("Unity.maxpat").open("x", encoding="utf-8") as file:
    json.dump(document, file, indent=2, allow_nan=False)
```

Max JSON represents each object as `{ "box": {...} }` and each cord as `{ "patchline": { "source": [id, outlet], "destination": [id, inlet] } }`. Port numbers are zero-based and relative to their patcher. Nested patchers have independent ID scopes. `Patch.box` accepts additional Max attributes, `Patch.obj` makes regular text objects, and `Patch.connect` has an optional `order` for explicit fan-out. Prefer `trigger` when computational ordering matters. Validate with `python patcher.py validate my.maxpat --strict`. The CLI accepts multiple `.maxpat` files and reports each separately; use `--kind` only for matching device roots.

The writer is a convenience layer over the graph representation saved by Max, not a Max compiler. For UI attributes or a complex object such as `poly~`, create a representative object in the target Max editor and inspect the serialized source or official help file. Do not invent port counts or attributes. Avoid manually modifying `.amxd` internals.

## Transfer source into an AMXD

1. In a new or disposable Live Set, create the appropriate Max Audio Effect, MIDI Effect or Instrument from Live's browser. For a clip MIDI Tool, use its template in the corresponding tool panel. Use Save As to create a new device with a distinct name before editing an existing work.
2. In current Live 12 versions, use the device title bar's `Edit in Max` context menu; in older versions use the Edit button. Open the generated `.maxpat` from the Max editor as a separate patcher. In patching mode, unlock both. Copy the needed objects and patchlines into the target device's root. Replace the template's duplicate I/O objects, preserving any needed native template support. For unusual/fresh versions, follow the target template's documented constraints.
3. For additional files, keep source and resources together; add dynamic file dependencies to the device project where needed. In the target device, inspect the parameters window, verify unique names and initial values, add the intended controls to Presentation, and enable Open in Presentation. Select an appropriate device width in Live/Max where supported. In the Patcher Inspector's Max for Live Attributes set minimum Live and Max versions based on the features actually required. If claiming older host compatibility, test that minimum or label it as intended and unverified.
4. Check Max Console. Enable Preview to test in Live if applicable. Save the target device via Max. Load the resulting `.amxd` from Live's User Library or a Browser Place onto the correct slot. MIDI Tools should be stored in the corresponding Live MIDI Tools location or supported browser place.
5. Keep the editable source separately. For sharing, use Max's Freeze and Save workflow to package dependencies, then reopen and test the frozen copy away from source dependencies. Files loaded only at runtime may need explicit project dependency inclusion or user selection. Do not embed third-party media/externals without the necessary rights and compatible binaries.

Official sources: [creating devices](https://docs.cycling74.com/userguide/m4l/live_creatingdevices/), [Max patcher window](https://docs.cycling74.com/userguide/patcher_window/), [sharing](https://docs.cycling74.com/userguide/m4l/live_sharing/), [freezing](https://docs.cycling74.com/userguide/m4l/live_freezing/), [minimum device requirements](https://help.ableton.com/hc/en-us/articles/4406321223186-Supporting-older-Live-versions-with-your-Max-for-Live-device), [Ableton Live 12 manual: Max for Live](https://www.ableton.com/en/manual/max-for-live/).
