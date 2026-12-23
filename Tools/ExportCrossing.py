"""Export Crossing.blend without changing the separate SunkenPassage collections."""
import runpy
from pathlib import Path
names=('Harbour','LostCity','DeepRift','KingsReach','FloodDoor','Cascade','Sounder','Omen')
runpy.run_path(str(Path(__file__).with_name('ExportPassage.py')),init_globals={'titles':names})
