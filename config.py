#Folder paths and settings
from pathlib import Path
# Base Folder
BASE_DIR = Path(__file__).resolve().parent

# Folder Paths
INPUT_FOLDER = BASE_DIR / "Input"
BACKUP_FOLDER = BASE_DIR / "Backup"
LOG_FOLDER = BASE_DIR / "Logs"

# Database
DATABASE = BASE_DIR / "Reports.db"