#!/bin/bash
export LLVM_SYS_221_PREFIX=/usr/lib/llvm-22
P=/home/user/pycc-next/target/release/pycc
cd "$(dirname "$0")"; mkdir -p o; : > res.tsv
for f in p/p_*.py; do n=$(basename $f .py)
  $P build $f --ext -o o/$n > o/$n.ext.txt 2>&1; e=$?
  $P check $f > o/$n.chk.txt 2>&1; c=$?
  first=$(grep -m1 '^error' o/$n.ext.txt | cut -c1-170)
  nerr=$(grep -c '^error' o/$n.ext.txt)
  printf "%s\text=%s\tnative_check=%s\tnerr=%s\t%s\n" "${n#p_}" $e $c $nerr "$first" >> res.tsv
done
