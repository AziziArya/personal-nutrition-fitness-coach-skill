#!/usr/bin/env python3
"""Build dist/personal-coach.zip (the file you upload to Claude Web > Settings > Skills).
The zip has ONE top-level folder, personal-coach/. Usage: python tools/package.py"""
import os, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC, OUT = os.path.join(ROOT, "personal-coach"), os.path.join(ROOT, "dist")
os.makedirs(OUT, exist_ok=True)
target = os.path.join(OUT, "personal-coach.zip")
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
    for r, ds, fs in os.walk(SRC):
        ds[:] = sorted(d for d in ds if d != "__pycache__")
        for f in sorted(fs):
            if f.endswith((".pyc", ".tmp")): continue
            p = os.path.join(r, f); z.write(p, os.path.relpath(p, ROOT))
print("built", target, "-", len(zipfile.ZipFile(target).namelist()), "files")
