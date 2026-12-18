import sys, runpy
args = sys.argv[1:]
orig = list(sys.argv)
script = expr = None
i = 0
while i < len(args):
    a = args[i]
    if a == "--": break
    if a in ("--python", "-P"): script = args[i+1]; i += 2; continue
    if a == "--python-expr": expr = args[i+1]; i += 2; continue
    i += 1
import bpy
if any(a == "--factory-startup" for a in args):
    bpy.ops.wm.read_factory_settings(use_empty=False)
sys.argv = ["blender"] + args
if expr: exec(compile(expr, "<expr>", "exec"), {"__name__": "__main__"})
if script: runpy.run_path(script, run_name="__main__")
sys.stdout.flush(); sys.stderr.flush()
import os; os._exit(0)
