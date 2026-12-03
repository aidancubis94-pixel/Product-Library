#!/bin/sh
# Composite every room scene (after place_products.py has rendered the layers), cropped in on the products.
# --crop u,v,w: centre and width in plate pixels; aspects match the schedule's frames:
#   1.7075 full frame, 1.4998 page 9 half frames, 0.8372 page 10 side-by-side frames.
set -e
cd "$(dirname "$0")"
F=1.7075; H9=1.4998; S10=0.8372
python3 composite.py 01-keypad      --plate p1.jpg  --crop 1110,780,1050  --aspect $F
python3 composite.py 02-touchscreen --plate p2.jpg  --crop 800,700,1300   --aspect $F
python3 composite.py 03-speakers    --plate p3.jpg  --crop 1344,560,1700  --aspect $F
python3 composite.py 04-outdoor     --plate p4.jpg  --crop 1330,620,1900  --aspect $F
python3 composite.py 05-camera      --plate p5.jpg  --crop 1560,560,1000  --aspect $F
python3 composite.py 06-doorbell    --plate p6.jpg  --crop 1150,720,1000  --aspect $F
python3 composite.py 07a-reader     --plate p7.jpg  --crop 960,700,900    --aspect $H9
python3 composite.py 07b-alarm      --plate p11.jpg --crop 1080,800,1500   --aspect $H9
python3 composite.py 08a-bosch      --plate p9.jpg  --crop 1360,860,600   --aspect $S10 --width 1500
python3 composite.py 08b-optex      --plate p10.jpg --crop 1344,760,1272  --aspect $S10 --width 1500
python3 composite.py 09-access-point --plate p12.jpg --crop 1357,470,1300 --aspect $F
