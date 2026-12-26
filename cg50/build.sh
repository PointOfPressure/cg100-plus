#!/bin/sh
# Builds build/CG50.g3a, the layer that runs fx-CG50 add-ins (docs/CG50-ADDINS.md).
set -e
cd "$(dirname "$0")"
TC=${TC:-sh-elf-}                # ../build.sh cg50 says where the compiler is
command -v "${TC}gcc" > /dev/null || TC=$HOME/.local/share/cg100-toolchain/bin/sh-elf-
CFLAGS="-m4-nofpu -mb -Os -std=gnu11 -ffreestanding -nostdlib -fno-builtin -fno-jump-tables -fno-common -Wall -Wextra"
mkdir -p build
"${TC}gcc" $CFLAGS -Wl,--no-warn-rwx-segments -T layer.ld -Wl,-Map=build/layer.map -o build/layer.elf \
    start.S main.c addin.c trap.c keys.c calls.c files.c heap.c store.c ui.c os.c util.c -lgcc
"${TC}objcopy" -O binary -j .text -j .rodata -j .data build/layer.elf build/layer.bin
"${TC}objdump" -d build/layer.elf > build/layer.dis
python3 mkg3a.py build/layer.bin build/CG50.g3a
"${TC}nm" build/layer.elf > build/layer.syms
# the test's own add-in (test/t50.c)
"${TC}gcc" $CFLAGS -Wl,--no-warn-rwx-segments -T test/t50.ld -o build/t50.elf test/t50.c -lgcc
"${TC}objcopy" -O binary -j .text build/t50.elf build/t50.bin
python3 mkg3a.py build/t50.bin build/T50.g3a "Test 50"
"${TC}size" build/layer.elf | tail -1
