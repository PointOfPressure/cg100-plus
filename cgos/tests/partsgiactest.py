#!/usr/bin/env python3
"""V200CORE: partstest.py with giac's file (tools/build-giac.sh) in storage beside the others. Prints 'passed N of M'."""
import os, runpy, sys
sys.argv = [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'partstest.py'), 'giac'] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
