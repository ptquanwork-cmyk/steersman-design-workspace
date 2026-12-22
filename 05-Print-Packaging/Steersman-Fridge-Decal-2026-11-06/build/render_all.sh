#!/bin/bash
BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
for v in A B; do for w in L R F; do "$BL" -b -P build/mock.py -- $v $w 64 1500 2000 2>&1 | grep -E 'Saved|Traceback'; done; done
