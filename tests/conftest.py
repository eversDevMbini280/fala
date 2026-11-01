"""Point the database at a temporary folder, before any import.
Redirige la base vers un dossier temporaire, avant tout import.
"""

import os
import tempfile

os.environ["FALA_DATA_DIR"] = tempfile.mkdtemp()
