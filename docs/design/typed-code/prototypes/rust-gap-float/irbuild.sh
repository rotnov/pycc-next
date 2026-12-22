#!/bin/bash
# usage: irbuild.sh in.ll out [pre]   (pre => run default<O3> first)
B=/usr/lib/llvm-22/bin; T=-mtriple=x86_64-unknown-linux-gnu
in=$1; out=$2
if [ "$3" = pre ]; then $B/opt $T -passes='default<O3>' $in -o $out.bc || exit 1; in=$out.bc; fi
$B/llc $T -O3 -relocation-model=pic -filetype=obj $in -o $out.o || exit 1
cc $out.o -L /home/user/pycc-next/target/release -lpycc_rt -o $out -lm
