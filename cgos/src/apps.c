/* The app table and the stubs for apps that are not built yet. */
#include "apps.h"
#include "parts.h"

bool os_extras = true;
char const cg_app_name[] = "CG100+";

char const *const app_names[APP_COUNT] = {
    "Calculate", "Equation", "Distribution", "Statistics", "Graph&Table",
    "Num Ineq", "Recursion", "Conic Graphs", "3D Graph", "Dyna Graph",
    "Spreadsheet", "Database", "Python", "Base-N", "Financial", "Geometry",
    "Prob Sim", "Memory", "System", "Exam Mode", "E-CON5",
};

/* An app that is not built yet has no run function (V101FIX: CG100+ never leaves itself for Casio's own): these two
   may be missing from the build; adding a file that defines one is all it takes.
   V200KINFIX: opening it says so in a pop-up over HOME (Kin1009's idea; it was a white page of its own) */
os_next_t exam_run(void) __attribute__((weak));

bool app_coming(int app, void (*behind)(void))
{
    if(apps[app].run && (app != 20 || os_extras)) return false;     /* (E-CON5: CG100+'s own, the + only) */
    popup_message(app_names[app], "Coming in a future update.", behind);
    return true;
}

/* These are in parts (docs/ARCHITECTURE.md): both in one */
os_next_t fin_run(void) { return PART_READY(apps, NULL) ? fin_main() : GO_HOME; }
os_next_t geom_run(void) { return PART_READY(apps, NULL) ? geom_main() : GO_HOME; }

os_next_t econ_run(void) { return PART_READY(econ, NULL) ? econ_main() : GO_HOME; }

/* V210PACK: and these (CGCASIO.CGP) */
#define IN_PART(app, pack) static os_next_t app##_open(void) { return PART_READY(pack, NULL) ? app##_run() : GO_HOME; }
IN_PART(eq, prob) IN_PART(numineq, prob) IN_PART(probsim, prob)
IN_PART(dist, stat) IN_PART(stat, stat) IN_PART(recur, stat)
IN_PART(gt, graph) IN_PART(dyna, graph) IN_PART(conic, solid) IN_PART(g3d, solid)
IN_PART(sheet, sheet) IN_PART(db, data)

app_t const apps[APP_COUNT] = {
    {"calc", calc_run}, {"equation", eq_open}, {"dist", dist_open}, {"stat", stat_open}, {"gt", gt_open},
    {"numineq", numineq_open}, {"recur", recur_open}, {"conic", conic_open}, {"g3d", g3d_open}, {"dyna", dyna_open},
    {"sheet", sheet_open}, {"db", db_open}, {"python", python_run}, {"basen", basen_run}, {"fin", fin_run},
    {"geom", geom_run}, {"probsim", probsim_open}, {"memory", memory_run}, {"sys", sys_run},
    {"exam", exam_run}, {"econ", econ_run},
};
