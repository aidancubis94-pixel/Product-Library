#!/bin/sh
# Composite every room scene (after place_products.py has rendered the layers), cropped in on the products.
# --crop u,v,w: centre and width in plate pixels. Aspects match the template's frames:
#   1.7065 full frame (725.6 x 425.2 pt), 1.4998 stacked half frames (453.7 x 302.5 pt).
set -e
cd "$(dirname "$0")"
F=1.7065; S=1.4998
python3 composite_image.py 01-keypad --plate m1.jpg --image ../ffe/pictures/control4-contemporary-keypad_SW_cutout.png --size 0.07488,0.11999 --ppm 461 --at 919.3,905 --crop 1000,900,1100 --aspect $F --gain 0.92 --tint 1,0.98,0.95   # Control4 image
python3 composite.py 02-touchscreen  --plate m2.jpg  --crop 1250,780,1100  --aspect $F
python3 composite.py 03-speakers     --plate m3.jpg  --crop 1344,560,2400  --aspect $F
python3 composite.py 04-outdoor      --plate m4.jpg  --crop 1344,760,2590  --aspect $F
python3 composite.py 05-camera       --plate m5.jpg  --crop 1600,800,1100  --aspect $F
python3 composite_image.py 06-intercom --plate m6.jpg --image ../ffe/pictures/control4-ds3-2kpfm-bl_cutout.png --size 0.130,0.257 --ppm 455 --at 1324,740 --crop 1200,800,1300 --aspect $F   # Control4 image, not the model
python3 composite_image.py 07a-reader --plate m7.jpg --image ../ffe/pictures/inner-range-sifer-994725_cutout.png --size 0.064,0.106 --ppm 461 --at 1395.2,725.9 --crop 1250,760,1100 --aspect $S   # Inner Range image
python3 composite.py 07b-alarm       --plate m1.jpg  --crop 960,760,1000   --aspect $S
python3 composite_image.py 08-sensor --plate m11.jpg --image ../ffe/pictures/bosch-blue-line-gen2_cutout.png --size 0.061,0.105 --ppm 417 --at 1381,325 --crop 1380,430,900 --aspect $F --gain 0.82 --tint 1,0.96,0.88   # Bosch image, tucked into the corner (m11: corner of the master bedroom; ppm from the 2.52 m corner height)
python3 composite.py 09-access-point --plate m10.jpg --crop 1400,520,1700  --aspect $F
