# EACT2: eActivity, an add-in of its own that CG100+ opens from its cell on HOME (cgos/src/home.c). It is
# CG100+'s own code with another main(): the maths, the graphs and the apps behind the strips are the same
# files, and what neither eActivity nor a strip uses is dropped by the linker (--gc-sections).
# Build it together with CG100+: both read and write CG100P.VAR and the settings file.
cmake_minimum_required(VERSION 3.15)
project(EACT VERSION 1.0 LANGUAGES C ASM)
include(${CMAKE_CURRENT_SOURCE_DIR}/../lib/cg100.cmake)

set(CGOS "${CMAKE_CURRENT_SOURCE_DIR}/../cgos/src")
file(GLOB EACT_SOURCES CONFIGURE_DEPENDS "${CGOS}/*.c")
list(REMOVE_ITEM EACT_SOURCES "${CGOS}/main.c" "${CGOS}/home.c" "${CGOS}/selftest.c")
cg100_addin(TARGET eact FILE "EACT.g3a" NAME "eActivity" ROM 3 ROM_K 2020
  ICON_UNS assets/icon-uns.png ICON_SEL assets/icon-sel.png
  # as cgos: the text of these files and of all that is link-time optimised is kept deflated, and unpacked before
  # main() (cgos/src/coldstr.c, a constructor)
  COLD conic.c help.c settings.c homesearch.c DEFLATE ../cgos/tools/deflate.py
  # ... and what a strip opens now and then is packed on its own. The code asks for the packs by these names
  # (cgos/src/coldstr.h), so the list is cgos/CMakeLists.txt's, less Python and the self-test, which are not in here
  LATE sci=*cgos/src/sci.c.obj,*cgos/src/sci_mr.c.obj bio=*cgos/src/sci_bio.c.obj chem=*cgos/src/sci_chem.c.obj phys=*cgos/src/sci_phys.c.obj gcse=*cgos/src/sci_gcse.c.obj solve=*cgos/src/x_solve.c.obj,*cgos/src/qpics.c.obj,*cgos/src/x_fbase.c.obj,*cgos/src/x_fdrv.c.obj,*cgos/src/x_eqx.c.obj,*cgos/src/question.c.obj,*cgos/src/x_usual.c.obj,*cgos/src/x_alg.c.obj,*cgos/src/x_mech.c.obj furth=*cgos/src/x_furth.c.obj catalog=*cgos/src/catalog.c.obj formula=*cgos/src/x_formula.c.obj,*cgos/src/x_freebody.c.obj check=*cgos/src/chk.c.obj cas=*cgos/src/cas.c.obj,*cgos/src/cas_alg.c.obj,*cgos/src/cas_any.c.obj,*cgos/src/cas_cmd.c.obj,*cgos/src/cas_eqw.c.obj,*cgos/src/cas_ineq.c.obj,*cgos/src/cas_int.c.obj,*cgos/src/cas_lines.c.obj,*cgos/src/cas_ode.c.obj,*cgos/src/cas_series.c.obj,*cgos/src/cas_show.c.obj,*cgos/src/cas_sim.c.obj,*cgos/src/cas_steps.c.obj,*cgos/src/cas_why.c.obj,*cgos/src/cas_tools.c.obj,*cgos/src/cas_trig.c.obj,*cgos/src/cas_wk1.c.obj,*cgos/src/giac_fb.c.obj,*cgos/src/shortcall.c.obj notes=*cgos/src/x_statnotes.c.obj cs=*cgos/src/cs.c.obj,*cgos/src/cs_*.c.obj,*cgos/src/x_basen.c.obj disc=*cgos/src/dm.c.obj,*cgos/src/dm_*.c.obj diff=*cgos/src/de.c.obj,*cgos/src/de_*.c.obj pract=*cgos/src/practise.c.obj show=*cgos/src/showme.c.obj apps=*cgos/src/geom.c.obj,*cgos/src/fin.c.obj,*cgos/src/finmath.c.obj,*cgos/src/fin_work.c.obj,*cgos/src/fin_art.c.obj,*cgos/src/cards.c.obj docs=*cgos/src/doc.c.obj,*cgos/src/doc_text.c.obj,*cgos/src/doc_calc.c.obj,*cgos/src/doc_cas.c.obj,*cgos/src/backpick.c.obj casapp=*cgos/src/cw_*.c.obj nview=*cgos/src/nfig.c.obj,*cgos/src/notes.c.obj,*cgos/src/notepage.c.obj units=*cgos/src/units.c.obj graph=*cgos/src/gt_graph.c.obj,*cgos/src/gt_sketch.c.obj,*cgos/src/gt_func.c.obj,*cgos/src/gt_table.c.obj,*cgos/src/gt_exact.c.obj,*cgos/src/gt_setup.c.obj,*cgos/src/dyna.c.obj,*cgos/src/recur_graph.c.obj solid=*cgos/src/g3d.c.obj,*cgos/src/g3d_draw.c.obj,*cgos/src/g3d_points.c.obj,*cgos/src/g3d_graph.c.obj,*cgos/src/g3d_art.c.obj,*cgos/src/conic_graph.c.obj stat=*cgos/src/stat.c.obj,*cgos/src/dist.c.obj,*cgos/src/stattests.c.obj,*cgos/src/recur.c.obj,*cgos/src/statdist.c.obj sheet=*cgos/src/sheet.c.obj,*cgos/src/csvio.c.obj,*cgos/src/matrix_ui.c.obj data=*cgos/src/cudb_img.c.obj,*cgos/src/db_assets.c.obj,*cgos/src/dblearn.c.obj,*cgos/src/dbtable.c.obj,*cgos/src/dbconst.c.obj,*cgos/src/database.c.obj prob=*cgos/src/probsim.c.obj,*cgos/src/probsim_anim_data.c.obj,*cgos/src/probsim_rng.c.obj,*cgos/src/equation.c.obj,*cgos/src/solver.c.obj,*cgos/src/numineq.c.obj qbig=*cgos/src/qpics_big.c.obj,*cgos/src/logos_q.c.obj vn=*cgos/src/vnsch.c.obj
  HEAP catalog
  # The parts (docs/ARCHITECTURE.md) are linked with one add-in and fit no other, so CG100+'s are of no use here: eActivity has
  # its own, all in one file beside it. Each is read from there when a strip first needs it
  PARTS .CGEACT.CGP=bio,chem,phys,gcse,solve,furth,formula,check,cas,cs,disc,diff,pract,show,apps,docs,casapp,nview,units,graph,solid,stat,sheet,data,prob,qbig,vn
  PARTS_NOTE parts-info.json
  PART_TABLES sci_chem sci_bio sci_phys sci_gcse xf_forms SU_MASS SU_KG SU_VOL SU_VOLCM SU_M3 SU_CONC SU_GDM SU_PRES SU_TEMP SU_ENERGY SU_KJ SU_TIME SU_LEN SU_MOL SU_DENS SU_PC SU_KJMOL SU_VOLT SU_HZ SU_SPEED sci_rf_f sci_rf_e sci_unc_f sci_unc_e
  SOURCES src/main.c ${EACT_SOURCES} "${CGOS}/unlz.S" "${CGOS}/mem.S" "${CGOS}/softdf.S")
target_include_directories(eact PRIVATE "${CGOS}")
# as cgos: the active theme's palette goes on the way to the display (theme.c)
target_link_options(eact PRIVATE -Wl,--wrap=dupdate -Wl,--wrap=cg_update_rect)
# ... a crash and abort() leave a record for CG100P.LOG (elog.c)
target_link_options(eact PRIVATE -Wl,--wrap=cu_panic_show -Wl,--wrap=abort)
# V103PERF: double's x, /, +, - and comparisons go to softdf.S first, as cgos
foreach(f mul div add sub)
  target_link_options(eact PRIVATE -Wl,--wrap=__${f}df3)
endforeach()
foreach(f eq ne lt le gt ge)
  target_link_options(eact PRIVATE -Wl,--wrap=__${f}df2)
endforeach()
# ... and the same flags, file by file (cgos/CMakeLists.txt says why): they must be the same everywhere to be inlined
foreach(f src/main.c ${EACT_SOURCES})
  get_filename_component(n "${f}" NAME_WE)
  if(NOT n MATCHES "^(g3d_draw|cudb_img|fxdraw|theme|inflate|keywait|boot)$")
    set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-move-loop-invariants -fno-tree-loop-im -fno-tree-dominator-opts -fno-caller-saves -fmerge-all-constants -fno-tree-sra -fno-reorder-blocks -fno-tree-pre -frename-registers -fno-tree-forwprop -fno-optimize-sibling-calls)
    if(n MATCHES "^(sci|sci_(mr|chem|bio|phys|gcse)|x_formula|x_freebody|x_solve|x_fbase|x_fdrv|x_furth|x_eqx|x_usual|x_alg|x_mech|qpics|x_statnotes|catalog|cs|cs_.*|x_basen|dm|dm_.*|geom|fin|finmath|fin_work|fin_art|cards|doc|doc_.*|cw_.*|de|de_.*|units|nfig|notes|notepage|practise|showme|question|qpics_big|logos_q|backpick|vnsch)$")          # (LATE, above)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-guess-branch-probability)
      if(n MATCHES "^(x_solve|x_furth|x_alg)$")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-ipa-sra -fno-inline-functions-called-once)
      endif()
      if(NOT n MATCHES "^(x_freebody|catalog)$")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-inline-small-functions)
      endif()
    elseif(n MATCHES "^(gt_graph|gt_sketch|gt_func|gt_table|gt_exact|gt_setup|dyna|recur_graph|g3d|g3d_draw|g3d_points|g3d_graph|g3d_art|conic_graph|stat|dist|stattests|recur|statdist|sheet|csvio|matrix_ui|cudb_img|db_assets|dblearn|dbtable|dbconst|database|probsim|probsim_anim_data|probsim_rng|equation|solver|numineq)$")          # (CGCASIO.CGP: Casio's apps. V210PACK)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-rename-registers -fno-guess-branch-probability)
      if(NOT n MATCHES "^(g3d.*|gt_graph|gt_func|dyna|recur_graph|conic_graph|probsim|cudb_img)$")      # (not what draws while a key is held)
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-schedule-insns2)
      endif()
    elseif(n MATCHES "^(shortcall|giac_fb|chk|cas(_[a-z0-9]*)?)$" AND NOT n STREQUAL "cas_core")         # (the symbolic maths, a part)
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -fno-merge-constants -fno-rename-registers)
      if(n STREQUAL "cas")
        set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -O2)
      endif()
    elseif(NOT n MATCHES "^(boot|main|coldstr|inflate|theme|elog|keywait|rigcfg)$")
      set_property(SOURCE "${f}" APPEND PROPERTY COMPILE_OPTIONS -flto)
    endif()
  endif()
endforeach()
target_link_options(eact PRIVATE -Wl,-O2 -flto=auto)
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/lto")
target_link_options(eact PRIVATE "-flto-incremental=${CMAKE_CURRENT_BINARY_DIR}/lto")
