import sys
import os

os.environ.setdefault('MPLBACKEND', 'Agg')

import matplotlib
matplotlib.use(os.environ.get('DAVE_TEST_MPL_BACKEND', 'Agg'), force=True)

myPath = os.path.dirname(os.path.abspath(__file__))
MAIN_PYTHON = os.path.abspath(os.path.join(myPath, '../../../main/python'))
if MAIN_PYTHON not in sys.path:
    sys.path.insert(0, MAIN_PYTHON)


APP_ROOT = os.path.dirname(os.path.abspath(__file__))
TEST_RESOURCES = os.path.join(APP_ROOT, '../../resources/pytest')
