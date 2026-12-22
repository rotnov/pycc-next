#!/bin/sh
# mk.sh in.pre.ll outexe
B=/usr/lib/llvm-22/bin; RT=${RT:-/home/user/pycc-next/target/release/libpycc_rt.a}
$B/opt -passes='default<O3>' "$1" -o "$2.bc" && $B/llc -O3 -filetype=obj -relocation-model=pic "$2.bc" -o "$2.o" && cc "$2.o" $RT -o "$2" -lm -lpthread -ldl
