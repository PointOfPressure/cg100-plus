# EACT2: eActivity, an add-in of its own that CG100+ opens from its cell on HOME (cgos/src/home.c). It is
# CG100+'s own code with another main(): the maths, the graphs and the apps behind the strips are the same
# files, and what neither eActivity nor a strip uses is dropped by the linker (--gc-sections).
# Build it together with CG100+: both read and write CG100P.VAR and the settings file.
cmake_minimum_required(VERSION 3.15)
project(EACT VERSION 1.0 LANGUAGES C ASM)
include(${CMAKE_CURRENT_SOURCE_DIR}/../lib/cg100.cmake)

set(CGOS "${CMAKE_CURRENT_SOURCE_DIR}/../cgos/src")
file(GLOB EACT_SOURCES CONFIGURE_DEPENDS "${CGOS}/*.c")
list(REMOVE_ITEM EACT_SOURCES "${CGOS}/main.c" "${CGOS}/home.c")
cg100_addin(TARGET eact FILE "EACT.g3a" NAME "eActivity" GIAC ROM 3
  ICON_UNS assets/icon-uns.png ICON_SEL assets/icon-sel.png
  # as cgos: the text of these files and of all that is link-time optimised is kept deflated, and unpacked before
  # main() (cgos/src/coldstr.c, a constructor)
  COLD x_eqx.c x_statnotes.c x_basen.c cas_cmd.c catalog.c x_solve.c x_mech.c x_alg.c help.c DEFLATE ../cgos/tools/deflate.py
  SOURCES src/main.c ${EACT_SOURCES})
target_include_directories(eact PRIVATE "${CGOS}")
# as cgos: the active theme's palette goes on the way to the display (theme.c)
target_link_options(eact PRIVATE -Wl,--wrap=dupdate -Wl,--wrap=cg_update_rect)
# ... a crash and abort() leave a record for CG100P.LOG (elog.c)
target_link_options(eact PRIVATE -Wl,--wrap=cu_panic_show -Wl,--wrap=abort)
# ... and the same flags, file by file (cgos/CMakeLists.txt says why): they must be the same everywhere to be inlined
foreach(f src/main.c ${EACT_SOURCES})
  get_filename_component(n "${f}" NAME_WE)
  if(NOT n MATCHES "^(g3d_draw|cudb_img|theme|inflate|keywait|boot)$")
    set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-move-loop-invariants -fno-tree-loop-im -fno-tree-dominator-opts -fno-caller-saves -fmerge-all-constants -fno-tree-sra -fno-reorder-blocks -fno-tree-pre -frename-registers -fno-tree-forwprop -fno-optimize-sibling-calls)
    if(NOT n MATCHES "^(boot|main|coldstr|inflate|theme|elog|keywait|rigcfg|x_formula)$")
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -flto)
    endif()
  endif()
endforeach()
target_link_options(eact PRIVATE -Wl,-O2 -flto=auto)
