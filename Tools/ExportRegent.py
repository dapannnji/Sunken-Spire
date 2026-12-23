"""Bake each sculpt relative to its joint, excluding the display-only underlayer."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('ExportPassage.py')),
    init_globals={'titles':('TideHelm','MoonComb','RibMantle','ConchGuard','DeepBracer','HandSeal','Pinion','GiltDigits')})
