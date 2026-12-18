"""Use the frozen Scout 131 wallet from each actual driver subprocess."""
from benchmarks.scripts import scout131
from tools import neon_detector_099_runtime as rt
assert rt.owner is scout131.g
rt.__file__ = __file__
rt.main()
