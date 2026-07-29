from database import create_tables
from importer import import_files
print("Creating Database...")

create_tables()

print("Done")

import_files()






