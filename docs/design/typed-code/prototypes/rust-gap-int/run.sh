#!/bin/sh
# run.sh pre.ll name -> prints Ir
./mk.sh "$1" "$2" 2>&1 | tail -3; ./$2 | tail -1; valgrind --tool=callgrind --callgrind-out-file=cg.x.$2 ./$2 2>&1 | grep Collected
