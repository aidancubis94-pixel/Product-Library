#!/bin/sh
# Composite every room scene (after place_products.py has rendered the layers), cropped in on the products.
# --crop u,v,w: centre and width in plate pixels. Aspects match the template's frames:
#   1.7065 full frame (725.6 x 425.2 pt), 1.4998 stacked half frames (453.7 x 302.5 pt).
set -e
cd "$(dirname "$0")"
F=1.7065; S=1.4998
python3 composite.py 01-keypad       --plate m1.jpg  --crop 1000,900,1100  --aspect $F
python3 composite.py 02-touchscreen  --plate m2.jpg  --crop 1250,780,1100  --aspect $F
python3 composite.py 03-speakers     --plate m3.jpg  --crop 1344,560,2400  --aspect $F
python3 composite.py 04-outdoor      --plate m4.jpg  --crop 1344,760,2590  --aspect $F
python3 composite.py 05-camera       --plate m5.jpg  --crop 1600,800,1100  --aspect $F
python3 composite_image.py 06-intercom --plate m6.jpg --image ../ffe/pictures/control4-ds3-2kpfm-bl_cutout.png --size 0.130,0.257 --ppm 455 --at 1324,740 --crop 1200,800,1300 --aspect $F   # Control4 image, not the model
python3 composite.py 07a-reader      --plate m7.jpg  --crop 1250,760,1100  --aspect $S
python3 composite.py 07b-alarm       --plate m1.jpg  --crop 960,760,1000   --aspect $S
python3 composite.py 08-sensor       --plate m9.jpg  --crop 1950,520,1300  --aspect $F
python3 composite.py 09-access-point --plate m10.jpg --crop 1400,520,1700  --aspect $F
