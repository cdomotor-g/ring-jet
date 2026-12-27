#!/bin/bash
# all twelve mouths, four at a time. usage: sweep.sh RUNDIR OUTDIR mesh iterations [mouths...]
R=$1 O=$2 H=$3 N=$4; shift 4; D=$(cd $(dirname $0); pwd); mkdir -p $R $O; S=${@:-blunt drawn round4 round9 round17 pier r9_blunt r9_wide r9_full r9_fish pier_fish r9_fish_tail}
export OMP_NUM_THREADS=1; printf "%s\n" $S | xargs -P4 -I{} sh -c "python3 $D/one.py $R/{} {} $H $N >$R/{}.out 2>&1; cp $R/{}/res.json $O/{}.json; tail -1 $R/{}.out"
