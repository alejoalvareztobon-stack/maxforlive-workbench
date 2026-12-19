#!/usr/bin/env python3
"""Create editable Max patch sources and statically inspect their graph."""

import argparse
import json
import math
import sys
from pathlib import Path


KINDS = ("audio-effect", "midi-effect", "instrument", "midi-tool")
DEFAULT_MAX_MAJOR = 9


class Patch:
    """Small JSON writer. Ports must be checked against Max object references."""

    def __init__(self, max_major=DEFAULT_MAX_MAJOR, *, max_minor=0, max_revision=0):
        self.patcher = {
            "fileversion": 1,
            "appversion": {"major": max_major, "minor": max_minor,
                           "revision": max_revision, "architecture": "x64"},
            "classnamespace": "box",
            "rect": [80.0, 80.0, 720.0, 480.0],
            "openinpresentation": 1,
            "boxes": [],
            "lines": [],
        }

    def box(self, key, maxclass, rect, inlets, outlets, **attributes):
        ident = f"obj-{key}"
        if any(item["box"]["id"] == ident for item in self.patcher["boxes"]):
            raise ValueError(f"duplicate object: {ident}")
        box = {"id": ident, "maxclass": maxclass, "numinlets": inlets,
               "numoutlets": len(outlets), "outlettype": list(outlets),
               "patching_rect": list(rect), **attributes}
        self.patcher["boxes"].append({"box": box})
        return ident

    def obj(self, key, text, rect, inlets, outlets):
        return self.box(key, "newobj", rect, inlets, outlets, text=text)

    def comment(self, key, text, rect, presentation=None):
        attrs = {"text": text}
        if presentation is not None:
            attrs.update(presentation=1, presentation_rect=list(presentation))
        return self.box(key, "comment", rect, 1, [], **attrs)

    def dial(self, key, name, rect, presentation, minimum, maximum, initial):
        ident = self.box(key, "live.dial", rect, 1, ["", "float"],
                         presentation=1, presentation_rect=list(presentation),
                         parameter_enable=1, varname=name,
                         saved_attribute_attributes={"valueof": {
                             "parameter_longname": name, "parameter_shortname": name,
                             "parameter_type": 0, "parameter_mmin": minimum,
                             "parameter_mmax": maximum, "parameter_initial_enable": 1,
                             "parameter_initial": [initial], "parameter_unitstyle": 1,
                         }})
        parameters = self.patcher.setdefault("parameters", {"parameterbanks": {}, "inherited_shortname": 1})
        parameters[ident] = [name, name, 0]
        return ident

    def connect(self, source, outlet, destination, inlet, *, order=None):
        line = {"source": [source, outlet], "destination": [destination, inlet]}
        if order is not None:
            line["order"] = order
        self.patcher["lines"].append({"patchline": line})

    def document(self):
        return {"patcher": self.patcher}


def stereo_trim(max_major=DEFAULT_MAX_MAJOR):
    p = Patch(max_major)
    p.comment(1, "Stereo Trim", [25, 15, 160, 22], [10, 8, 160, 22])
    source = p.obj(2, "plugin~", [30, 70, 65, 22], 2, ["signal", "signal"])
    gain = p.dial(3, "Gain", [235, 45, 70, 55], [10, 35, 70, 55], 0.0, 1.0, 0.5)
    ready = p.obj(4, "live.thisdevice", [340, 45, 100, 22], 1, ["bang", "int", "int"])
    ramp_message = p.obj(5, "pack 0. 20", [235, 130, 75, 22], 2, [""])
    ramp = p.obj(6, "line~ 0.5", [235, 180, 70, 22], 2, ["signal", "bang"])
    left = p.obj(7, "*~", [30, 245, 40, 22], 2, ["signal"])
    right = p.obj(8, "*~", [130, 245, 40, 22], 2, ["signal"])
    sink = p.obj(9, "plugout~", [30, 325, 70, 22], 2, ["signal", "signal"])
    p.connect(ready, 0, gain, 0)
    p.connect(gain, 0, ramp_message, 0)
    p.connect(ramp_message, 0, ramp, 0)
    p.connect(source, 0, left, 0)
    p.connect(source, 1, right, 0)
    p.connect(ramp, 0, left, 1)
    p.connect(ramp, 0, right, 1)
    p.connect(left, 0, sink, 0)
    p.connect(right, 0, sink, 1)
    return p


def midi_through(max_major=DEFAULT_MAX_MAJOR):
    p = Patch(max_major)
    p.comment(1, "MIDI Through", [25, 15, 150, 22], [10, 8, 150, 22])
    p.comment(2, "Passes incoming MIDI bytes unchanged.", [25, 50, 250, 22], [10, 35, 220, 22])
    source = p.obj(3, "midiin", [35, 100, 60, 22], 1, ["int"])
    sink = p.obj(4, "midiout", [35, 185, 65, 22], 1, [])
    p.connect(source, 0, sink, 0)
    return p


def sine_pluck(max_major=DEFAULT_MAX_MAJOR):
    p = Patch(max_major)
    p.comment(1, "Sine Pluck", [25, 15, 160, 22], [10, 8, 160, 22])
    p.comment(2, "Mono / velocity / fixed decay", [25, 45, 200, 22], [10, 35, 195, 22])
    notes = p.obj(3, "notein", [35, 90, 65, 22], 1, ["int", "int", "int"])
    on = p.obj(4, "stripnote", [35, 145, 70, 22], 2, ["int", "int"])
    ordered = p.obj(5, "t b i", [35, 195, 60, 22], 1, ["bang", "int"])
    frequency = p.obj(6, "mtof", [110, 245, 55, 22], 1, [""])
    oscillator = p.obj(7, "cycle~", [110, 295, 60, 22], 2, ["signal"])
    velocity = p.obj(8, "/ 635.", [255, 195, 60, 22], 2, ["float"])
    held = p.obj(9, "f 0.", [255, 245, 55, 22], 2, ["float"])
    envelope_message = p.box(10, "message", [255, 295, 105, 22], 2, [""], text="$1 5 0. 180")
    envelope = p.obj(11, "line~", [255, 340, 60, 22], 2, ["signal", "bang"])
    amp = p.obj(12, "*~", [110, 385, 40, 22], 2, ["signal"])
    sink = p.obj(13, "plugout~", [110, 430, 75, 22], 2, ["signal", "signal"])
    p.connect(notes, 1, on, 1)
    p.connect(notes, 0, on, 0)
    p.connect(on, 1, velocity, 0)
    p.connect(velocity, 0, held, 1)
    p.connect(on, 0, ordered, 0)
    p.connect(ordered, 1, frequency, 0)
    p.connect(frequency, 0, oscillator, 0)
    p.connect(ordered, 0, held, 0)
    p.connect(held, 0, envelope_message, 0)
    p.connect(envelope_message, 0, envelope, 0)
    p.connect(oscillator, 0, amp, 0)
    p.connect(envelope, 0, amp, 1)
    p.connect(amp, 0, sink, 0)
    p.connect(amp, 0, sink, 1)
    return p


STARTERS = {"audio-effect": stereo_trim, "midi-effect": midi_through, "instrument": sine_pluck}


def is_int(value):
    return type(value) is int


def rectangle(value):
    return (isinstance(value, list) and len(value) == 4
            and all(type(n) is int or (type(n) is float and math.isfinite(n)) for n in value)
            and value[2] > 0 and value[3] > 0)


def object_name(box):
    text = box.get("text")
    if box.get("maxclass") == "newobj" and isinstance(text, str) and text.strip():
        return text.split()[0]
    maxclass = box.get("maxclass")
    return maxclass if isinstance(maxclass, str) else None


def validate(document, kind=None):
    """Return (errors, warnings) with nested graph paths; never executes Max code."""
    errors, warnings = [], []

    def check_graph(graph, path):
        if not isinstance(graph, dict):
            errors.append(f"{path}: patcher must be an object")
            return {}
        if "rect" in graph and not rectangle(graph["rect"]):
            errors.append(f"{path}: invalid patcher rect")
        boxes, lines = graph.get("boxes"), graph.get("lines")
        if not isinstance(boxes, list) or not isinstance(lines, list):
            errors.append(f"{path}: boxes and lines must be arrays")
            return {}
        objects = {}
        for index, wrapper in enumerate(boxes):
            location = f"{path}/boxes[{index}]"
            box = wrapper.get("box") if isinstance(wrapper, dict) else None
            if not isinstance(box, dict):
                errors.append(f"{location}: expected box object")
                continue
            ident = box.get("id")
            if not isinstance(ident, str) or not ident:
                errors.append(f"{location}: missing object id")
                continue
            location = f"{path}/{ident}"
            if ident in objects:
                errors.append(f"{location}: duplicate object id")
                continue
            objects[ident] = box
            if not isinstance(box.get("maxclass"), str) or not box["maxclass"].strip():
                errors.append(f"{location}: missing maxclass")
            if box.get("maxclass") == "newobj" and (
                not isinstance(box.get("text"), str) or not box["text"].strip()
            ):
                errors.append(f"{location}: newobj requires object text")
            for field in ("numinlets", "numoutlets"):
                count = box.get(field)
                if count is None:
                    warnings.append(f"{location}: {field} not declared; verify ports in Max")
                elif not is_int(count) or count < 0:
                    errors.append(f"{location}: invalid {field}")
            types = box.get("outlettype")
            if types is not None and (not isinstance(types, list) or
                any(not isinstance(t, str) for t in types) or
                (is_int(box.get("numoutlets")) and len(types) != box["numoutlets"])):
                errors.append(f"{location}: outlettype does not match declared outlets")
            for field in ("patching_rect", "presentation_rect"):
                if field in box and not rectangle(box[field]):
                    errors.append(f"{location}: invalid {field}")
            if box.get("presentation") == 1 and "presentation_rect" not in box:
                warnings.append(f"{location}: presentation box has no explicit presentation_rect")
            if "patcher" in box:
                check_graph(box["patcher"], location)

        parameters = graph.get("parameters")
        if isinstance(parameters, dict):
            for key in parameters:
                # Nested parameter IDs use :: paths. Other keys carry bank metadata.
                if key.startswith("obj-") and "::" not in key and key not in objects:
                    warnings.append(f"{path}: parameter map refers to missing object {key}")

        connections = set()
        connected_out, connected_in = set(), set()
        for index, wrapper in enumerate(lines):
            location = f"{path}/lines[{index}]"
            line = wrapper.get("patchline") if isinstance(wrapper, dict) else None
            if not isinstance(line, dict):
                errors.append(f"{location}: expected patchline object")
                continue
            endpoints = []
            for field, count_field in (("source", "numoutlets"), ("destination", "numinlets")):
                endpoint = line.get(field)
                if (not isinstance(endpoint, list) or len(endpoint) != 2 or
                    not isinstance(endpoint[0], str) or not is_int(endpoint[1]) or endpoint[1] < 0):
                    errors.append(f"{location}: invalid {field} endpoint")
                    continue
                ident, port = endpoint
                if ident not in objects:
                    errors.append(f"{location}: {field} object {ident} does not exist")
                    continue
                count = objects[ident].get(count_field)
                if is_int(count) and port >= count:
                    errors.append(f"{location}: {field} port {port} outside {ident} ({count} ports)")
                    continue
                endpoints.append((ident, port))
            if len(endpoints) == 2:
                connection = tuple(endpoints)
                if connection in connections:
                    warnings.append(f"{location}: duplicate patchline {connection}")
                connections.add(connection)
                connected_out.add(endpoints[0])
                connected_in.add(endpoints[1])

        if path == "patcher" and kind:
            names = {ident: object_name(box) for ident, box in objects.items()}
            def require(candidates, connected, direction):
                matching = {ident for ident, name in names.items() if name in candidates}
                if not matching:
                    errors.append(f"{path}: {kind} expects root {direction} ({', '.join(sorted(candidates))})")
                elif not any(ident in matching for ident, _ in connected):
                    warnings.append(f"{path}: {direction} exists but has no connected port")

            if kind == "audio-effect":
                require({"plugin~"}, connected_out, "input")
            if kind in ("audio-effect", "instrument"):
                require({"plugout~"}, connected_in, "output")
            if kind in ("instrument", "midi-effect"):
                require({"midiin", "notein", "ctlin", "bendin", "xnotein", "mpeparse"}, connected_out, "MIDI input")
            if kind == "midi-effect":
                require({"midiout", "noteout", "ctlout", "bendout", "xnoteout"}, connected_in, "MIDI output")
            if kind == "midi-tool":
                require({"live.miditool.out"}, connected_in, "MIDI Tool output")
        return objects

    if not isinstance(document, dict) or "patcher" not in document:
        errors.append("document: expected a top-level patcher")
    else:
        check_graph(document["patcher"], "patcher")
    return errors, warnings


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON numeric constant: {value}")


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique_keys, parse_constant=reject_constant)


def parse_max_version(value):
    parts = value.split(".")
    if len(parts) != 3 or any(not part.isascii() or not part.isdecimal() for part in parts):
        raise argparse.ArgumentTypeError("use MAJOR.MINOR.REVISION, for example 9.1.5")
    version = tuple(map(int, parts))
    if version[0] not in (8, 9):
        raise argparse.ArgumentTypeError("this writer supports Max 8 and 9 format metadata")
    return version


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="write an editable starter patch")
    new.add_argument("kind", choices=STARTERS)
    new.add_argument("output", type=Path)
    version_options = new.add_mutually_exclusive_group()
    version_options.add_argument("--max-major", type=int, choices=(8, 9), default=DEFAULT_MAX_MAJOR,
                                 help="Max format major (default: 9)")
    version_options.add_argument("--max-version", type=parse_max_version,
                                 help="exact format metadata, e.g. 9.1.5 or 8.6.2")
    new.add_argument("--force", action="store_true", help="replace an existing source file")
    check = commands.add_parser("validate", help="check patch structure and optional root I/O contract")
    check.add_argument("files", nargs="+", type=Path)
    check.add_argument("--kind", choices=KINDS, help="for track devices with conventional root I/O, or clip MIDI Tools")
    check.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = parser.parse_args(argv)
    if args.command == "new":
        try:
            if args.output.suffix.lower() != ".maxpat":
                raise ValueError("output must use .maxpat; save native .amxd through Max for Live")
            major, minor, revision = args.max_version or (args.max_major, 0, 0)
            document = STARTERS[args.kind](major).document()
            document["patcher"]["appversion"].update(minor=minor, revision=revision)
            errors, warnings = validate(document, args.kind)
            if errors or warnings:
                raise ValueError("starter validation failed: " + "; ".join(errors + warnings))
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("w" if args.force else "x", encoding="utf-8", newline="\n") as handle:
                json.dump(document, handle, indent=2, ensure_ascii=False, allow_nan=False)
                handle.write("\n")
            print(f"Created {args.output} (editable Max source)")
            return 0
        except (OSError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
    failed = False
    for path in args.files:
        try:
            if path.suffix.lower() != ".maxpat":
                raise ValueError("validator accepts .maxpat sources only")
            errors, warnings = validate(load(path), args.kind)
        except (OSError, ValueError, UnicodeError) as exc:
            errors, warnings = [str(exc)], []
        for level, messages in (("ERROR", errors), ("WARNING", warnings)):
            for message in messages:
                print(f"{path}: {level}: {message}")
        print(f"{path}: {len(errors)} error(s), {len(warnings)} warning(s)")
        failed |= bool(errors or (args.strict and warnings))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
