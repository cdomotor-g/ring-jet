#!/bin/bash
# lines: name|kind|args(json or rn)|Q|U|h|it   (3 at a time by default)
xargs -P ${NP:-4} -d '\n' -I{} bash -c 'IFS="|" read -r n t k q u h i <<< "$1"; s=run2d.py; [ $t = pod ] && s=pod.py; ../v/bin/python $s ../c3/$n "$k" $q $u $h $i >> ../c3/log.txt 2>&1' _ {}
