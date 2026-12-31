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
set(CGOS_PYPLUS pyplus=mpy129/*.c.obj,mpy/py/formatfloat.c.obj)      # (LATE, below: in front of python, for it prints decimals with that one's file)
# V210NUMPY: numpy for the + 's Python, written with its interpreter's own calls
file(GLOB CGOS_NUMPY CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/numpy/*.c")
list(APPEND CGOS_SOURCES ${CGOS_MPY} ${CGOS_MPY129} ${CGOS_NUMPY} "${CMAKE_CURRENT_SOURCE_DIR}/mpy/switch.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/unlz.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/mem.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/softdf.S")
cg100_addin(TARGET cgos FILE "CGOS.g3a" NAME "CG100+" ROM 3 ROM_K 2020
  ICON_UNS assets/icon-uns.png ICON_SEL assets/icon-sel.png
  # (V210PACK: no COLD files, whose text is deflated by itself: build.sh packs all of the add-in, cgos/stub/README.md)
  DEFLATE tools/deflate.py
  # all the constants of these files, tables too, deflated: each pack is unpacked the first time its app (or for the
  # science forms, HOME's search too) is opened (src/coldstr.h)
  LATE ${CGOS_PYPLUS} sci=src/sci.c.obj,src/sci_mr.c.obj bio=src/sci_bio.c.obj chem=src/sci_chem.c.obj phys=src/sci_phys.c.obj gcse=src/sci_gcse.c.obj solve=src/x_solve.c.obj,src/x_topics.c.obj,src/qpics.c.obj,src/x_fbase.c.obj,src/x_fdrv.c.obj,src/x_eqx.c.obj,src/x_usual.c.obj,src/x_alg.c.obj,src/x_mech.c.obj furth=src/x_furth.c.obj flook=src/x_flook.c.obj,src/lk_fpure.c.obj,src/lk_fmore.c.obj fview=src/formview.c.obj,src/fpic.c.obj,src/x_look.c.obj,src/x_xlook.c.obj,src/lk_pure.c.obj,src/lk_stat.c.obj,src/lk_form.c.obj,src/lk_words.c.obj,src/lk_draw.c.obj catalog=src/catalog.c.obj formula=src/x_formula.c.obj,src/x_freebody.c.obj check=src/chk.c.obj cas=src/cas.c.obj,src/cas_alg.c.obj,src/cas_any.c.obj,src/cas_cmd.c.obj,src/cas_eqw.c.obj,src/cas_ineq.c.obj,src/cas_int.c.obj,src/cas_lines.c.obj,src/cas_ode.c.obj,src/cas_series.c.obj,src/cas_show.c.obj,src/cas_sim.c.obj,src/cas_steps.c.obj,src/cas_why.c.obj,src/cas_tools.c.obj,src/cas_trig.c.obj,src/cas_wk1.c.obj,src/giac_fb.c.obj,src/shortcall.c.obj notes=src/x_statnotes.c.obj cs=src/cs.c.obj,src/cs_*.c.obj,src/x_basen.c.obj disc=src/dm.c.obj,src/dm_*.c.obj diff=src/de.c.obj,src/de_*.c.obj test=src/selftest.c.obj pract=src/practise.c.obj show=src/showme.c.obj apps=src/geom.c.obj,src/fin.c.obj,src/finmath.c.obj,src/fin_work.c.obj,src/fin_art.c.obj,src/cards.c.obj docs=src/doc.c.obj,src/doc_text.c.obj,src/doc_calc.c.obj,src/doc_cas.c.obj casapp=src/cw_*.c.obj nview=src/nfig.c.obj,src/notes.c.obj,src/notepage.c.obj rfs=src/rfont_s.c.obj rfn=src/rfont_n.c.obj rfl=src/rfont_l.c.obj rfc=src/rfont_c.c.obj rfb=src/rfont_b.c.obj rfm=src/rfont_m.c.obj tex=src/tex.c.obj,src/txfont_15.c.obj,src/txfont_17.c.obj,src/txfont_19.c.obj texm=src/txfont_24.c.obj texl=src/txfont_28.c.obj texin=src/texin.c.obj python=mpy/*.c.obj numpy=numpy/*.c.obj units=src/units.c.obj graph=src/gt_graph.c.obj,src/gt_sketch.c.obj,src/gt_func.c.obj,src/gt_table.c.obj,src/gt_exact.c.obj,src/gt_setup.c.obj,src/dyna.c.obj,src/recur_graph.c.obj solid=src/g3d.c.obj,src/g3d_draw.c.obj,src/g3d_points.c.obj,src/g3d_graph.c.obj,src/g3d_art.c.obj,src/conic_graph.c.obj stat=src/stat.c.obj,src/dist.c.obj,src/stattests.c.obj,src/recur.c.obj,src/statdist.c.obj sheet=src/sheet.c.obj,src/csvio.c.obj,src/matrix_ui.c.obj data=src/cudb_img.c.obj,src/db_assets.c.obj,src/dblearn.c.obj,src/dbtable.c.obj,src/dbconst.c.obj,src/database.c.obj prob=src/probsim.c.obj,src/probsim_anim_data.c.obj,src/probsim_rng.c.obj,src/equation.c.obj,src/solver.c.obj,src/numineq.c.obj
  # this one in memory of the heap; the others, that are no part, in static RAM (512 KiB for all: tests/latetest.py looks)
  HEAP catalog
  # (mpy/switch.S is not in one: both interpreters go through it)
  # and these, code and all, are files of their own, read when they are opened (docs/ARCHITECTURE.md, src/parts.h)
  PARTS CGFORMS.CGP=sci,fview CGPYTHON.CGP=pyplus CGPY194.CGP=python CGNUMPY.CGP=numpy CGMATHS.CGP=solve,formula,cas,check CGFURTH.CGP=furth,flook CGBIO.CGP=bio CGCHEM.CGP=chem CGPHYS.CGP=phys CGGCSE.CGP=gcse CGCS.CGP=cs CGDISC.CGP=disc CGAPPS.CGP=apps CGUNITS.CGP=units CGDIFF.CGP=diff CGFONT.CGP=rfs,rfn,rfl,rfc,rfb,rfm,tex,texm,texl,texin CGTEST.CGP=test CGPRACT.CGP=pract CGSHOW.CGP=show CGDOCS.CGP=docs CGCAS.CGP=casapp CGNOTES.CGP=nview CGCASIO.CGP=graph,solid,stat,sheet,data,prob
  PARTS_NOTE parts-info.json
  PART_INSIDE numpy=pyplus
  # (SU_... and the forms that several subjects have: the engine's, that the subjects' tables point to; only its own code reads those)
  PART_TABLES sci_chem sci_bio sci_phys sci_gcse xf_forms SU_MASS SU_KG SU_VOL SU_VOLCM SU_M3 SU_CONC SU_GDM SU_PRES SU_TEMP SU_ENERGY SU_KJ SU_TIME SU_LEN SU_MOL SU_DENS SU_PC SU_KJMOL SU_VOLT SU_HZ SU_SPEED sci_rf_f sci_rf_e sci_unc_f sci_unc_e
  SOURCES ${CGOS_SOURCES})
# THEME1: the active theme's palette goes on the way to the display (src/theme.c)
target_link_options(cgos PRIVATE -Wl,--wrap=dupdate -Wl,--wrap=cg_update_rect)
# V101CRASH: a crash and abort() leave a record for CG100P.LOG, and the crash screen is CG100+'s own (src/elog.c)
target_link_options(cgos PRIVATE -Wl,--wrap=cu_panic_show -Wl,--wrap=abort)
# V103PERF: double's x, /, +, - and comparisons go to src/softdf.S first; what it leaves goes on to libgcc's
foreach(f mul div add sub)
  target_link_options(cgos PRIVATE -Wl,--wrap=__${f}df3)
endforeach()
foreach(f eq ne lt le gt ge)
  target_link_options(cgos PRIVATE -Wl,--wrap=__${f}df2)
endforeach()
set_source_files_properties(${CGOS_MPY} PROPERTIES COMPILE_OPTIONS "-I${CMAKE_CURRENT_SOURCE_DIR}/mpy;-DNDEBUG;-w;-fno-merge-constants")
set_source_files_properties(${CGOS_NUMPY} PROPERTIES COMPILE_OPTIONS "-I${CMAKE_CURRENT_SOURCE_DIR}/mpy129;-DNDEBUG;-w;-fno-merge-constants;-fno-rename-registers;-fno-schedule-insns2")
if(CGOS_MPY129)
  set_source_files_properties(${CGOS_MPY129} PROPERTIES COMPILE_OPTIONS "-I${CMAKE_CURRENT_SOURCE_DIR}/mpy129;-DNDEBUG;-w;-fno-merge-constants")
  foreach(f vm gc map mpz runtime obj objfun)      # PY129: what every step of a script goes through, for speed
    set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/mpy129/py/${f}.c" APPEND PROPERTY COMPILE_OPTIONS -O2)
  endforeach()
endif()
# A small build loads faster and leaves the heap more (the core's limit: ROM_K above, a file of 2 MiB). Measured (V101GEOM3, V110G3D) on all of CG100+ at -Os: the passes switched off here
# cost code on the SH-4, renaming registers saves some, and link-time optimisation saves 30 KB more (-flto=auto: 9 s a
# build). The flags must be the same in every file, or nothing is inlined
# from one to another. Left as they were: what draws or inflates against the clock (3D Graph's picture, My files'
# pictures, the theme's rows, the power-off effects), and from link-time optimisation the --wrap'd calls above (theme, elog, boot, keywait),
# main, coldstr, inflate, and rigcfg (its id is patched in the file).
# And the LATE files (x_formula, x_freebody, x_solve and its x_f..., x_eqx, x_alg, x_mech, x_statnotes, the science forms): unpacking theirs at the start made that longer (V110FMPURE:
# the Further types' text: 25 ms)
# V110FMMECH: and catalog, the search's text: with it a key pressed at once after a long off was heard 20 ms later (v200snaptest)
# V110PYTHON: not the interpreter (mpy/): it keeps its own flags, and its stack switch is no code to move about
set(CGOS_OWN ${CGOS_SOURCES})
list(REMOVE_ITEM CGOS_OWN ${CGOS_MPY} ${CGOS_MPY129} ${CGOS_NUMPY} "${CMAKE_CURRENT_SOURCE_DIR}/mpy/switch.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/unlz.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/mem.S" "${CMAKE_CURRENT_SOURCE_DIR}/src/softdf.S")
foreach(f ${CGOS_OWN})
  get_filename_component(n "${f}" NAME_WE)
  if(NOT n MATCHES "^(g3d_draw|cudb_img|fxdraw|theme|inflate|keywait|boot)$")
    set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-move-loop-invariants -fno-tree-loop-im -fno-tree-dominator-opts -fno-caller-saves -fmerge-all-constants -fno-tree-sra -fno-reorder-blocks -fno-tree-pre -frename-registers -fno-tree-forwprop -fno-optimize-sibling-calls)
    if(n MATCHES "^(sci|sci_(mr|chem|bio|phys|gcse)|x_formula|x_freebody|x_solve|x_fbase|x_fdrv|x_furth|x_eqx|x_usual|x_topics|x_alg|x_mech|qpics|x_statnotes|catalog|cs|cs_.*|x_basen|dm|dm_.*|geom|fin|finmath|fin_work|fin_art|cards|rfont_.|tex|texin|txfont_..|doc|doc_.*|cw_.*|de|de_.*|units|nfig|notes|notepage|selftest|practise|showme|formview|fpic|x_look|x_flook|x_xlook|lk_.*)$")          # (LATE, above)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-guess-branch-probability)
      if(NOT n MATCHES "^(x_formula|sci_chem|sci_bio|sci_phys)$")          # (1 KB less; x_formula: 0.1 KB more; the others: LATE_CODE, below)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-tree-fre)
      endif()
      if(n MATCHES "^(x_solve|x_furth)$")          # (its inliner's choices: 1.2 KB less, 17 KB before edx-fix4's helpers were noinline)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-ipa-sra -fno-inline-functions-called-once)
      endif()
      if(NOT n MATCHES "^(x_freebody|catalog)$")  # (forms: 13 KB less; what they reckon with is in the cas, eval and distmath files)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-inline-small-functions)
      endif()
      if(n MATCHES "^(x_solve|x_fbase|x_fdrv|x_furth|x_eqx|x_usual|x_topics|x_mech|catalog)$")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-tree-sink -fno-tree-copy-prop)
      endif()
      if(n STREQUAL "x_alg")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-ipa-sra -fno-inline-functions-called-once)
      endif()
      if(n MATCHES "^sci_(chem|bio|phys|gcse)$")  # (parts: what packs best, not what is shortest: 13 KB more code, 12 KB less in the file)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-schedule-insns2 -fno-rename-registers -fno-delayed-branch -fno-tree-tail-merge)
      endif()
      # V200SIZE: parts are packed, and code whose registers and order are not shuffled packs 10 to 14 % smaller for 0.4 % more of it. Forms:
      # both; Geometry and Financial, which draw while a key is held, and the symbolic maths (below) keep the order, which is there for speed
      if(n MATCHES "^(sci|sci_mr|x_formula|x_freebody|x_solve|x_fbase|x_fdrv|x_furth|qpics|x_eqx|x_usual|x_topics|x_alg|x_mech|x_statnotes|cs|cs_.*|x_basen|dm|dm_.*|doc|doc_.*|cw_.*|units|nfig|notes|notepage|selftest|practise|showme)$")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-rename-registers -fno-schedule-insns2 -fno-delayed-branch -fno-tree-tail-merge)
      elseif(n MATCHES "^(geom|fin|finmath|fin_work|fin_art|cards|de|de_.*)$")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-rename-registers)
      endif()
    elseif(n MATCHES "^(gt_graph|gt_sketch|gt_func|gt_table|gt_exact|gt_setup|dyna|recur_graph|g3d|g3d_draw|g3d_points|g3d_graph|g3d_art|conic_graph|stat|dist|stattests|recur|statdist|sheet|csvio|matrix_ui|cudb_img|db_assets|dblearn|dbtable|dbconst|database|probsim|probsim_anim_data|probsim_rng|equation|solver|numineq)$")          # (CGCASIO.CGP: Casio's apps. V210PACK)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-rename-registers -fno-guess-branch-probability)
      if(NOT n MATCHES "^(g3d.*|gt_graph|gt_func|dyna|recur_graph|conic_graph|probsim|cudb_img)$")      # (not what draws while a key is held)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-schedule-insns2)
      endif()
    elseif(n MATCHES "^(shortcall|giac_fb|chk|cas(_[a-z0-9]*)?)$" AND NOT n STREQUAL "cas_core")         # (the symbolic maths, a part)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-rename-registers)
      if(n STREQUAL "cas")          # (what all of it goes through, for speed)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -O2)
      endif()
    elseif(NOT n MATCHES "^(boot|main|coldstr|inflate|theme|elog|keywait|rigcfg)$")
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -flto)
    endif()
  endif()
endforeach()
target_link_options(cgos PRIVATE -Wl,-O2 -flto=auto)       # (-O2: strings that end alike are one)
# Every build links two or three times (lib/coldlink.py): a part whose code is the same is not compiled again, in those and in
# the next build of this folder. The file is the same byte for byte (23 Dec)
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/lto")
target_link_options(cgos PRIVATE "-flto-incremental=${CMAKE_CURRENT_BINARY_DIR}/lto")