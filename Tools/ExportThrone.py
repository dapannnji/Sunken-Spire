"""Re-export the eight throne collections in their animated local frames."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('ExportPassage.py')),
    init_globals={'titles':('Basilica','Watcher','Meridian','CrownGate','Reliquary','Quill','Shoal','Votive')})
