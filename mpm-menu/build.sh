#!/bin/sh
# Builds build/mpm.bin: the Casio Unlocked loader from its public source, with our
# menu in place of its menu.c, draw.c and nav.c. The rest of it is compiled as it is.
#   CU_LOADER=<your clone of cu-loader>   (else it is cloned into build/)
set -e
cd "$(dirname "$0")"
COMMIT=f95c5df
TC=${CG_TOOLCHAIN:-$HOME/.local/share/cg100-toolchain}/bin/sh-elf-
mkdir -p build
if [ -z "$CU_LOADER" ]; then
    CU_LOADER=build/cu-loader
    [ -d $CU_LOADER ] || git clone -q https://github.com/PointOfPressure/cu-loader $CU_LOADER
    git -C $CU_LOADER checkout -q $COMMIT
fi
case $(git -C "$CU_LOADER" rev-parse HEAD) in
    $COMMIT*) ;;
    *) echo "this menu was written for cu-loader $COMMIT: git -C $CU_LOADER checkout $COMMIT"; exit 1;;
esac
link_kept() { S=$1; KEPT="$S/calc/start.S $S/calc/vbr.S $S/calc/os_calc.c $S/calc/hw_calc.c $S/util.c $S/list.c
      $S/launch.c $S/exam.c $S/poweron.c $S/osapp.c"; }
link() { # name, sources
    n=$1; shift
    "${TC}gcc" -m4-nofpu -mb -Os -ffreestanding -nostdlib -fno-builtin -fno-jump-tables -Wall -Wextra \
        -Wl,--no-warn-rwx-segments -T "$S/calc/loader.ld" -Wl,-Map=build/$n.map -I"$S" -o build/$n.elf "$@" -lgcc
    "${TC}objcopy" -O binary -j .text -j .rodata -j .data build/$n.elf build/$n.bin
}
link_kept $CU_LOADER/src
link loader $KEPT "$S/nav.c" "$S/draw.c" "$S/menu.c"        # unchanged, for the tests
link mpm $KEPT menu.c screens.c ui.c
# the note for SYSTEM.g3a (mailbox.h) must stay free
end=$("${TC}nm" build/mpm.elf | awk '$3 == "_bss_end" { print $1 }')
[ $((0x$end)) -le $((0x8c7ffe00)) ] || { echo "too big: ends at $end"; exit 1; }
echo "build/mpm.bin: $(wc -c < build/mpm.bin) bytes, in memory up to $end"
