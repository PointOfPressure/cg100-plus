#!/bin/sh
# Runs the built menu, and the unchanged loader for comparison, in the CG100 emulator.
#   EMU=<emulator source> CU_OS=<Casio Unlocked's OS 02.00 image> test/run.sh [test name]
# The first run boots the OS (about a minute) and keeps the machine in build/home.snap.
set -e
cd "$(dirname "$0")"
EMU=${EMU:?set it to the folder with the Go source of the CG100 emulator}
GO=${GO:-go}
TC=${CG_TOOLCHAIN:-$HOME/.local/share/cg100-toolchain}/bin/sh-elf-
export CU_OUT="$(cd .. && pwd)/build/test" CU_MENU="$(cd .. && pwd)/build/mpm.bin" CU_MPM="$(cd .. && pwd)/build/loader.bin" CU_OS
export CU_SNAP="$CU_OUT/home.snap"
mkdir -p "$CU_OUT"
mark() { # file id name flags
    "${TC}gcc" -m4-nofpu -mb -nostdlib -DID=$2 $4 -Wl,-Ttext=0x300000 -o "$CU_OUT/$1.elf" mark.S 2>/dev/null
    "${TC}objcopy" -O binary -j .text "$CU_OUT/$1.elf" "$CU_OUT/$1.bin"
    python3 mkg3a.py "$CU_OUT/$1.bin" "$3" "$CU_OUT/$1.g3a"
}
mark MARKA 1 "Mark A" -DCHAIN
mark MARKB 2 "Mark B"
for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14; do
    n="App $i"; [ $i = 05 ] && n=""
    mark APP$i ${i#0} "$n"
done
for n in mpm loader; do "${TC}nm" ../build/$n.elf > "$CU_OUT/$n.sym"; done
cp ../system/SYSTEM.g3a "$CU_OUT/"
printf '{"Replace":{"%s/zz_cumenu_test.go":"%s/emu_test.go"}}' "$EMU" "$PWD" > "$CU_OUT/overlay.json"
cd "$EMU"
"$GO" test -overlay "$CU_OUT/overlay.json" -c -o "$CU_OUT/emu.test" .
[ -f "$CU_SNAP" ] || "$CU_OUT/emu.test" -test.run 'TestCUBase$' -test.v
"$CU_OUT/emu.test" -test.run "${1:-TestCURun}" -test.v
