"""Write how the pieces of a fleet belong together, without baking anything (a second or two):

    blender -b --factory-startup -P tools/rigs.py -- mixtape [more districts]
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art"))
from wheels import write_rigs

for name in sys.argv[sys.argv.index("--") + 1:]:
    write_rigs(name, importlib.import_module(name + "_v").RIGS)
