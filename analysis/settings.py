"""Fixed dates and labels for the archived case study."""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("Caleb", "Xavier", "Zayne", "Sylus", "Rafayel")
# Latest creation date observed in both source files. Treat this as a reference,
# not as a claim about the exact moment the searches were run.
REFERENCE = date(2025, 7, 4)
START = date(2025, 3, 30)
END = date(2025, 6, 28)
WINDOWS = (4, 8, 13, 26, 52)
