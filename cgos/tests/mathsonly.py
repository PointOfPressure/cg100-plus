"""A calculator with A-level Maths and Further Maths and none of the other subjects' parts: what most of the maths suites were recorded on.
Their searches stay what they were whatever is added to Biology or Computer Science (V200SUBJ). Import it before the first run."""
import os
os.environ.update(SIM_SUBJ='maths,further=all', SIM_NOPART='bio,chem,phys,gcse,cs,disc')
