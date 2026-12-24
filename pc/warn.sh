#!/bin/bash
# warn.sh: what clang finds suspicious in the game's source (missing return, values never set)
cd "$(dirname "$(readlink -f "$0")")/.."; export N=~/Android/Sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin
one() { $N/i686-linux-android21-clang -std=gnu99 -fgnu89-inline -funsigned-char -fms-extensions -ffreestanding -fsyntax-only -Wno-everything -Wno-int-conversion -Wno-incompatible-pointer-types -Wno-incompatible-function-pointer-types -Wno-implicit-function-declaration -Wno-implicit-int -Wreturn-type -Wuninitialized -Wsometimes-uninitialized -Wconditional-uninitialized -Isrc $1 2>&1 | grep -E 'warning|error'; }
export -f one; ls build/pc/game/*.i.c | xargs -P$(nproc) -I{} bash -c 'one {}' | sed 's/build\/gsrc\///' | sort -u
