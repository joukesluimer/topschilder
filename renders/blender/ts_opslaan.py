"""Schrijft de WebP's opnieuw uit een bewaarde ruwe render (TS_KEEP), zonder opnieuw te renderen.

    Blender -b --factory-startup --python renders/blender/ts_opslaan.py -- <scène> <raw.png>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ts_lib as L  # noqa: E402

name, raw = sys.argv[sys.argv.index("--") + 1:][:2]
arr = L.postprocess(raw, seed=len(name))
for r in L.save_webps(arr, f"tool-{name}"):
    print("OPGESLAGEN", *r)
