# Live parameters, interface, and API

## Parameters, presentation and state

Prefer native `live.dial`, `live.slider`, `live.toggle`, `live.menu`, `live.numbox` or `live.text` controls when they match the interaction. `live.button` is for momentary triggering; choose an appropriate toggle type for persistent on/off. Set automation eligibility, type, short/long names, min/max or enum, units, defaults and initial-value enable explicitly in the Inspector or serialized attributes. Preserve parameter identities when editing released devices so existing Live Sets and automation lanes can recall correctly.

For hand-authored patches, inspect a saved native UI object from the target Max version in addition to the object reference. The `Patch.dial` helper shows a common numeric float configuration using `parameter_enable`, `varname`, `saved_attribute_attributes.valueof`, and the patcher-level parameters map. Verify in Max's parameters window; numeric unit-style codes should follow the target object's Inspector. Feed meaningful ranges into DSP (smooth where needed). A Live control normally emits the value from its first outlet; other outlets may expose normalized or specialized values. Check each object's exact outlet definitions.

- Separate patching layout from presentation with `presentation` and `presentation_rect` for visible elements, and `openinpresentation` for the root. Preview in Live at actual device height and width. Ensure readable labels and values; avoid clipped controls. Use theme-appropriate colors and avoid relying solely on color for state.
- Use `live.thisdevice` when initialized device/Live state is needed. Its initialization bang can recur on reload or preset load; make setup idempotent. Re-read recalled parameters instead of setting defaults on every bang. Prefer `set` or documented silent update messages when synchronizing UI and model without feedback.
- Complex patterns can use `pattr` or `pattrstorage` with the documented parameter mode; confirm serialization and whether a separate file is needed. `autopattr` alone does not automatically enroll all controls as Live parameters. Use local names in named state objects. Test Save Set / close / reopen, device duplication, preset recall, automation and Undo where applicable.

Docs: [device parameters](https://docs.cycling74.com/userguide/m4l/live_parameters/), [device interfaces](https://docs.cycling74.com/userguide/m4l/live_userinterfaces/), [live.dial](https://docs.cycling74.com/reference/live.dial/), [live.thisdevice](https://docs.cycling74.com/reference/live.thisdevice/), [pattrstorage](https://docs.cycling74.com/reference/pattrstorage/), [Max for Live limitations and pattr](https://docs.cycling74.com/userguide/m4l/live_limitations/).

## Live Object Model and API

Use the version-appropriate LOM reference for exact property names, types, valid paths and Get/Set/Observe/Call permissions. Example concepts are the `live_set` Song, `this_device` Device and `live_set view` Song.View. Use `this_device canonical_parent` when appropriate, but remember that nested rack chains can have a different parent type than a track. Walk parent objects and validate their types if a track is needed. Use `live.path` to resolve a current object, `live.object` to query/set/call allowed operations, `live.observer` to receive supported property changes, and `live.remote~` when documented real-time DeviceParameter control is needed.

For example, observe Song tempo by resolving `live_set`, passing its ID to an observer configured for `tempo`, and handling updates in the UI/control-rate graph. Do not poll tempo at signal rate. For a target clip, resolve it when needed and verify the slot contains a clip before calling a method. Distinguish a clip from its slot or an arranger position. Test track duplication, target deletion, frozen tracks and empty clip slots as applicable.

### JavaScript lifecycle

Use `v8` or `v8ui` for new JavaScript in Max 9, and legacy `js`/`jsui` for a Max 8.6 target. The official Max JS API documents engine-specific support. Do not use LiveAPI global initialization or from the high-priority scheduler. Drive setup from `live.thisdevice` through `deferlow`, then instantiate `LiveAPI`. Treat API IDs as session-local. Invalidate/re-resolve when target paths change or IDs become zero. Use independent observers for independent properties and unsubscribe/release them as appropriate. In observer callbacks, schedule mutations separately via the low-priority queue and guard against notification feedback. Never assume every readable property is writable or observable. Check [compatibility](compatibility.md) for newer clip and mapping APIs.

This minimal script reads tempo after initialization. Connect `live.thisdevice` left outlet → `deferlow` → `v8 tempo.js` → display/debug in Max 9, or use `js tempo.js` on Max 8.6. It uses syntax supported by both engines. A production device should add observer/refresh handling if it needs ongoing changes.

```javascript
autowatch = 1;
inlets = 1;
outlets = 1;
function bang() {
    try {
        var song = new LiveAPI(null, "live_set");
        if (song.id === 0) return;
        var value = song.get("tempo");
        var bpm = Number(value instanceof Array ? value[0] : value);
        if (isFinite(bpm)) outlet(0, bpm);
    } catch (error) {
        post("Tempo read: " + error + "\n");
    }
}
```

For writable features, constrain edits to the user-selected scope, validate the target before mutations, and handle invalid/deleted objects. Avoid API updates in audio-per-sample loops. For Live 12+, consider `live.modulate~` for modulation of a target parameter and `live.remote~` for direct real-time parameter control. They have different mapping and automation semantics; consult the object reference before selecting one. `live.map` helps obtain parameters interactively. Release mappings on teardown or target change when appropriate. Use newer mapping features only on hosts that support them.

Docs: [Live Object Model](https://docs.cycling74.com/apiref/lom/), [Max JS engines](https://docs.cycling74.com/userguide/javascript/), [LiveAPI](https://docs.cycling74.com/apiref/js/liveapi/), [live.path](https://docs.cycling74.com/reference/live.path/), [live.object](https://docs.cycling74.com/reference/live.object/), [live.observer](https://docs.cycling74.com/reference/live.observer/), [live.remote~](https://docs.cycling74.com/reference/live.remote~/), [live.modulate~](https://docs.cycling74.com/reference/live.modulate~/), [live.map](https://docs.cycling74.com/reference/live.map/), [deferlow](https://docs.cycling74.com/reference/deferlow/).
