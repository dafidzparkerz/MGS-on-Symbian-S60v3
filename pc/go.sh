#!/bin/bash
# go.sh SCRIPT OUTDIR [disc]: runs the test program
D=$(dirname "$(readlink -f "$0")")/..; export FIRST=${3:-1}; timeout ${T:-100} unshare -Urpf --kill-child ${BIN:-$D/build/mgspc} "$(ls $D/../*"(Disc ${3:-1}).bin")|$(ls $D/../*"(Disc $((3-${3:-1}))).bin")" $1 $2 2>&1
