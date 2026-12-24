#!/bin/bash
# ub.sh dir: a copy of the port in dir, built with checks for array bounds, shifts by 32 and more, division by 0, odd addresses
cd "$(dirname "$(readlink -f "$0")")/.."; mkdir -p $1; rsync -a --exclude build ./ $1/; for x in ../*.bin ../*.cue; do ln -sf "$(readlink -f "$x")" $1/../; done; for x in decomp psyq_sdk ref; do ln -sfn $PWD/../$x $1/../$x; done
mkdir -p $1/build; export XF="-fsanitize=array-bounds,shift-exponent,integer-divide-by-zero,alignment -fsanitize-minimal-runtime -fsanitize-recover=all -fno-sanitize-link-runtime"; bash $1/pc/mk2.sh
