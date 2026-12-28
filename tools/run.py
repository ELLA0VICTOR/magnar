# blender -b -P run.py -- script.py name ... : runs one of these files as if it were started by plain Python
import sys, os, runpy
a=sys.argv[sys.argv.index('--')+1:]; here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); sys.argv=a; runpy.run_path(os.path.join(here,a[0]),run_name='__main__')
