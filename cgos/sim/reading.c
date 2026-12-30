/* EACT5: sim --reading: the texts that are only in the C sources (Computer Science's facts, the science forms' notes and tables), in the
   calculator's codes, for tools/allnotes.py. A record a line, its parts between 1F: C name text; T subject topic form, then its rows (a table);
   N subject topic form text */
#include "cs.h"
#include "sci.h"
#include <stdio.h>

extern cs_topic_t const cs_facts;

int reading_cli(void)
{
    for(int i = 0; i < cs_facts.n; i++) printf("C\x1f%s\x1f%s\n", cs_facts.t[i].name, cs_facts.t[i].page);
    sci_subject_t const *const all[] = { &sci_phys, &sci_chem, &sci_bio, &sci_gcse };
    for(int s = 0; s < 4; s++) for(int g = 0; g < all[s]->ngroups; g++) for(int k = 0; k < all[s]->groups[g].n; k++) {
        sci_group_t const *gr = &all[s]->groups[g];
        sci_form_t const *f = &gr->forms[k];
        if(f->page) {
            printf("T\x1f%s\x1f%s\x1f%s", all[s]->name, gr->name, f->name);
            for(int r = 0; f->page[r]; r++) printf("\x1f%s", f->page[r]);
            printf("\n");
        }
        if(f->note) printf("N\x1f%s\x1f%s\x1f%s\x1f%s\n", all[s]->name, gr->name, f->name, f->note);
    }
    return 0;
}
