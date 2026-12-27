#!/bin/sh
# Everything after a change of the CAD: cables, checks, files to print, meshes for the pictures and the website. About four minutes.
cd "$(dirname "$0")/.." && PY=".venv/Scripts/python -X utf8" && mkdir -p cad/out/log && L=cad/out/log
$PY cad/parts.py > $L/parts.txt && $PY cad/wires.py > $L/wires.txt && $PY cad/parts.py >> $L/parts.txt || { cat $L/parts.txt $L/wires.txt; exit 1; }
$PY cad/check.py > $L/check.txt 2>&1 & $PY cad/scene.py > $L/scene.txt 2>&1 & $PY cad/report.py --export > $L/report.txt 2>&1 & wait
$PY cad/motion.py > $L/motion.txt 2>&1 & $PY cad/worn.py > $L/worn.txt 2>&1 & $PY cad/web.py > $L/web.txt 2>&1 & wait
tail -n 12 $L/wires.txt $L/check.txt $L/motion.txt $L/report.txt $L/scene.txt $L/worn.txt $L/web.txt
