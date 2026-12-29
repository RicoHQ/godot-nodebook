#!/bin/sh
# Usage: ./build.sh <godot-docs checkout> <output folder>
set -e
HERE=$(cd "$(dirname "$0")" && pwd); DOCS=$(cd "$1" && pwd); mkdir -p "$2" work; OUT=$(cd "$2" && pwd); W=$(cd work && pwd)
(cd "$DOCS" && SPHINX_NO_DESCRIPTIONS=1 sphinx-build -q -b json -j auto -D sphinx_tabs_valid_builders=json \
  -D extensions=sphinx_tabs.tabs,sphinxcontrib.video,gdscript,gdshader,classref_admonitions,bbcode -D html_js_files= -d "$W/doctrees" . "$W/json")
[ -f "$W/img.json" ] || python3 "$HERE/tools/images.py" "$W/json/_images" "$W/img" "$W/img.json"
python3 "$HERE/build.py" --json "$W/json" --docs "$DOCS" --img "$W/img" --manifest "$W/img.json" --out "$OUT"
