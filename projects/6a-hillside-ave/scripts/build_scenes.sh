#!/bin/sh
# Composite every room scene (after place_products.py has rendered the layers).
set -e
cd "$(dirname "$0")"
A=--aspect
python3 composite.py 01-keypad --plate p1.jpg --ring 1161,815,80
python3 composite.py 02-touchscreen --plate p2.jpg
python3 composite.py 03-speakers --plate p3.jpg
python3 composite.py 04-outdoor --plate p4.jpg
python3 composite.py 05-camera --plate p5.jpg --ring 1640,470,85
python3 composite.py 06-doorbell --plate p6.jpg --ring 1226,720,62
python3 composite.py 07a-reader --plate p7.jpg --ring 1047,690,55 $A 1.4998
python3 composite.py 07b-alarm --plate p8.jpg --ring 900,516,70 --ring 518,695,52 $A 1.4998
python3 composite.py 08-sensors --plate p9.jpg --ring 1331,914,60 --ring 1173,415,38
python3 composite.py 09-access-point --plate p10.jpg
