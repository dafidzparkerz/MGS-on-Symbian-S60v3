#!/bin/bash
# mk2.sh: mk.sh, and only what went wrong
cd "$(dirname "$(readlink -f "$0")")/.."; mkdir -p build; bash pc/mk.sh > build/mk.log 2>&1 || { echo "BUILD FAILED"; tail -${LN:-12} build/mk.log | cut -c1-250; exit 1; }; grep -E 'rror|undefined|[1-9][0-9]* failed$|missing' build/mk.log | cut -c1-250 | head -30; exit 0
