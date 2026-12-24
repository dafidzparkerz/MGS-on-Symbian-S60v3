#!/bin/bash
# sweep.sh OUT DISC BLANKS STAGE...: every stage by itself with random buttons, four at a time; what went wrong is listed by place
cd "$(dirname "$(readlink -f "$0")")/.."; export O=$1 DISC=$2 B=$3; shift 3; mkdir -p $O
one() { local d=$O/$1; mkdir -p $d; local s=${AT:-500}; { echo "480 START 4"; echo "$s stage:$1"; for i in 100 250 $((B/2)) $((B-20)); do echo "$((s+i)) shot"; done; echo "$((s+B)) end"; } > $d/sc; RAND=${R:-1} GOD=1 FAST=${FAST-1} T=${T:-50} bash pc/go.sh $d/sc $d $DISC > $d/l 2>&1; grep -q '^result 0' $d/l && echo "ok   $1" || echo "FAIL $1 $(grep -E 'CRASH|HANG|SMASH' $d/l | head -1 | cut -c1-90)"; }
export -f one; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}' | sort > $O/result; grep -c ok $O/result; grep FAIL $O/result
A2=~/Android/Sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-symbolizer
for x in "$@"; do grep -hE ' NULL ' $O/$x/l | sed "s/$/ $x/"; done | awk '{k=$3" "$4; if(!(k in n)) {n[k]=0; f[k]=$6" "$7} n[k]++} END {for(k in n) print n[k],k,f[k]}' | sort -rn > $O/null
while read n a b ad st; do echo "NULL x$n $($A2 -e build/mgspc --no-inlines -s 0x$a | grep -v '^$' | paste -sd' ') < $($A2 -e build/mgspc --no-inlines -s 0x$b | grep -v '^$' | paste -sd' ') addr $ad first $st"; done < $O/null
for x in $(grep FAIL $O/result | awk '{print $2}'); do echo "-- $x"; N=1 M=5 bash pc/bt.sh $O/$x/l; done
grep -h 'not there yet' $O/*/l | sed 's/^\[[0-9]*\] //' | sort | uniq -c | sort -rn
