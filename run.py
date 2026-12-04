"""Run from a downloaded source tree without an editable installation."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from travel_intelligence.pipeline import main
if __name__ == '__main__':
    main(default_root=ROOT)
