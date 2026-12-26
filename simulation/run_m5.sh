#!/bin/bash
export WM_PROJECT_DIR=/usr/share/openfoam FOAM_ETC=/usr/share/openfoam/etc OMP_NUM_THREADS=1
cd ~/wm/c4/m5; decomposePar > log.d 2>&1 || exit 1
exec mpirun --allow-run-as-root --oversubscribe -np 4 simpleFoam -parallel > log.s 2>&1
