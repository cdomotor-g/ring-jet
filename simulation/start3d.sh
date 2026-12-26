#!/bin/bash
# start3d.sh CASE SOURCECASE : map a first guess from SOURCECASE, split in 4, solve
export WM_PROJECT_DIR=/usr/share/openfoam FOAM_ETC=/usr/share/openfoam/etc OMP_NUM_THREADS=1
cd $1; rm -rf 0.org; cp -r 0 0.org
[ -n "$2" ] && mapFields $2 -consistent -sourceTime latestTime > log.map 2>&1
decomposePar > log.d 2>&1 || exit 1
mpirun --allow-run-as-root --oversubscribe -np 4 simpleFoam -parallel > log.s 2>&1
