#!/bin/bash
# bt.sh LOG: names for the addresses of the last crash in a log
D=$(dirname "$(readlink -f "$0")")/..; A2=~/Android/Sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-symbolizer
grep -E '^BT|CRASH|SMASH|NULL' $1 | tail -${N:-3} | cut -c1-200; for a in $(grep -E 'CRASH' $1 | tail -1 | grep -oE 'at [0-9a-f]+' | cut -c4-) $(grep '^BT' $1 | tail -1 | cut -c3-); do $A2 -e $D/build/mgspc --no-inlines -s 0x$a 2>/dev/null | grep -v '^$' | paste -sd' '; done | head -${M:-14}
