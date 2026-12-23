#!/bin/bash
# usage: ndlink.sh in.ll(pre) dir exe ; relinks <dir>/<exe> with main object built from in.ll
B=/usr/lib/llvm-22/bin; T=-mtriple=x86_64-unknown-linux-gnu; C=/tmp/claude-0/s/477519438617/scratchpad/gapB/linkcap
in=$1; d=$2; e=$3
$B/opt $T -passes='default<O3>' $in -o $in.bc || exit 1
$B/llc $T -O3 -relocation-model=pic -filetype=obj $in.bc -o $in.o || exit 1
cc $C/$e/pycc_ext_module.o $(sed -n 2p $C/$e/args.txt) $C/$e/pycc_embed_launcher.o $in.o -L /home/user/pycc-next/target/release -lpycc_rt $d/$e.pycc/lib/libpython3.15.so.1.0 -Xlinker -rpath -Xlinker '$ORIGIN/'$e.pycc/lib -o $d/$e -lm
