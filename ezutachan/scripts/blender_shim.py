#!/opt/bpyenv/bin/python
"""Stand-in for the `blender` program, using the official bpy module from PyPI (Blender 4.5 LTS).
Supports: -b, --factory-startup, --version, --python/-P <file>, --python-expr <code>, -- <args>."""
import sys, runpy
argv = sys.argv[1:]
if "--version" in argv or "-v" in argv:
    import bpy; print("Blender " + bpy.app.version_string); sys.exit(0)
rest = argv[argv.index("--") + 1:] if "--" in argv else []
head = argv[:argv.index("--")] if "--" in argv else argv
script = expr = None
i = 0
while i < len(head):
    a = head[i]
    if a in ("--python", "-P"): script = head[i + 1]; i += 2; continue
    if a == "--python-expr": expr = head[i + 1]; i += 2; continue
    i += 1
import bpy  # noqa
sys.argv = ["blender"] + argv
code = 0
try:
    if script: runpy.run_path(script, run_name="__main__")
    elif expr: exec(compile(expr, "<expr>", "exec"), {"__name__": "__main__"})
except SystemExit as e:
    code = e.code or 0
sys.exit(code)
