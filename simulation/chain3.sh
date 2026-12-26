#!/bin/bash
export WM_PROJECT_DIR=/usr/share/openfoam FOAM_ETC=/usr/share/openfoam/etc OMP_NUM_THREADS=1
cd /root/wm/src; ../v/bin/python run3d_v3.py ../c4/m4 '{"s":12,"xb1":100,"xb2":180,"xj":245}' .0177 .1 500 > ../c4/m4.txt 2>&1
./start3d.sh /root/wm/c4/m4 /root/wm/c4/peek2
