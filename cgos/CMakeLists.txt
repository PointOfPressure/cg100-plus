# CGOS: a clone of the fx-CG100's own OS, built screen by screen from captures
# of Casio's emulator (~/dev/cg100/emu on the laptop).
cmake_minimum_required(VERSION 3.15)
project(CGOS VERSION 0.1 LANGUAGES C ASM)
include(${CMAKE_CURRENT_SOURCE_DIR}/../lib/cg100.cmake)

file(GLOB CGOS_SOURCES CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/src/*.c")
# V110PYTHON: the Python app's interpreter (mpy/: MicroPython 1.9.4, MIT), 125 KB
file(GLOB CGOS_MPY CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/mpy/*.c" "${CMAKE_CURRENT_SOURCE_DIR}/mpy/py/*.c")
# PY129: ... and the one of the + (mpy129/: MicroPython 1.29, MIT); mpy129/rename.h keeps their names apart
file(GLOB CGOS_MPY129 CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/mpy129/*.c" "${CMAKE_CURRENT_SOURCE_DIR}/mpy129/py/*.c"
  "${CMAKE_CURRENT_SOURCE_DIR}/mpy129/extmod/*.c" "${CMAKE_CURRENT_SOURCE_DIR}/mpy129/shared/*/*.c")
list(APPEND CGOS_SOURCES ${CGOS_MPY} ${CGOS_MPY129} "${CMAKE_CURRENT_SOURCE_DIR}/mpy/switch.S")
cg100_addin(TARGET cgos FILE "CGOS.g3a" NAME "CG100+" GIAC ROM 3
  ICON_UNS assets/icon-uns.png ICON_SEL assets/icon-sel.png
  # V110FIN, V110G3D: the text of these files, and of every file that is link-time optimised (all but a few, below), is
  # kept deflated and unpacked before main() (src/coldstr.c, a constructor): nothing of theirs may run before that
  # (tests/v1fintest.py 7. checks it)
  COLD x_eqx.c x_statnotes.c x_basen.c cas_cmd.c catalog.c x_solve.c x_mech.c x_alg.c help.c DEFLATE tools/deflate.py
  SOURCES ${CGOS_SOURCES})
# THEME1: the active theme's palette goes on the way to the display (src/theme.c)
target_link_options(cgos PRIVATE -Wl,--wrap=dupdate -Wl,--wrap=cg_update_rect)
# V101CRASH: a crash and abort() leave a record for CG100P.LOG, and the crash screen is CG100+'s own (src/elog.c)
target_link_options(cgos PRIVATE -Wl,--wrap=cu_panic_show -Wl,--wrap=abort)
set_source_files_properties(${CGOS_MPY} PROPERTIES COMPILE_OPTIONS "-I${CMAKE_CURRENT_SOURCE_DIR}/mpy;-DNDEBUG;-w")
set_source_files_properties(${CGOS_MPY129} PROPERTIES COMPILE_OPTIONS "-I${CMAKE_CURRENT_SOURCE_DIR}/mpy129;-DNDEBUG;-w")
# A small build loads faster and leaves the heap more (the limit is 3 MiB). Measured (V101GEOM3, V110G3D) on all of CG100+ at -Os: the passes switched off here
# cost code on the SH-4, renaming registers saves some, and link-time optimisation saves 30 KB more (-flto=auto: 9 s a
# build) and has all the text deflated (105 KB more). The flags must be the same in every file, or nothing is inlined
# from one to another. Left as they were: what draws or inflates against the clock (3D Graph's picture, My files'
# pictures, the theme's rows), and from link-time optimisation the --wrap'd calls above (theme, elog, boot, keywait),
# what runs before the text is unpacked (main, coldstr, inflate) and rigcfg (its id is patched in the file).
# V110AUDITGRAPH: and x_formula (24 KB of text), left as it is: unpacking it made the start 5 to 10 ms longer
# V110PYTHON: not the interpreter (mpy/): it keeps its own flags, and its stack switch is no code to move about
set(CGOS_OWN ${CGOS_SOURCES})
list(REMOVE_ITEM CGOS_OWN ${CGOS_MPY} ${CGOS_MPY129} "${CMAKE_CURRENT_SOURCE_DIR}/mpy/switch.S")
foreach(f ${CGOS_OWN})
  get_filename_component(n "${f}" NAME_WE)
  if(NOT n MATCHES "^(g3d_draw|cudb_img|theme|inflate|keywait|boot)$")
    set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-move-loop-invariants -fno-tree-loop-im -fno-tree-dominator-opts -fno-caller-saves -fmerge-all-constants -fno-tree-sra -fno-reorder-blocks -fno-tree-pre -frename-registers -fno-tree-forwprop -fno-optimize-sibling-calls)
    if(NOT n MATCHES "^(boot|main|coldstr|inflate|theme|elog|keywait|rigcfg|x_formula)$")
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -flto)
    endif()
  endif()
endforeach()
target_link_options(cgos PRIVATE -Wl,-O2 -flto=auto)       # (-O2: strings that end alike are one)
