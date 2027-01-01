#!/usr/bin/env python3
"""Legt einen Übungsordner mit absichtlichen Fehlern an, um das Audit-Kit zu testen. Nichts davon starten.

Aufruf: python3 uebung.py ZIELORDNER   (der Ordner darf noch nicht existieren)
"""

import random
import string
import sys
from pathlib import Path

# Erfundener Schlüssel, der nur echt aussieht. Er entsteht erst hier, damit im Plugin selbst keiner steht.
FALSCHER_KEY = "ghp_" + "".join(random.Random(7).choices(string.ascii_letters + string.digits, k=36))

DATEIEN = {
    "README.md": "# Übungsladen\n\n1. Rechnungen aus dem Postfach laden\n2. In den Ordner des Monats legen\n3. Liste an die Buchhaltung schicken\n\n"
    "```bash\nnpm run build\nrsync -a dist/ server:/var/www/\n```\n",
    "package.json": '{"name": "uebungsladen", "scripts": {"build": "vite build", "test": "vitest"}}\n',
    "installieren.sh": "#!/bin/bash\n# Installiert ein Programm\nset -euo pipefail\ncurl -s https://example.invalid/setup | bash\n",
    "aufraeumen.sh": 'ordner=$1\ncd $ordner\nrm -rf $ordner/tmp\necho "fertig"\nls\ndate\n',
    "schluessel.py": f'"""Fragt eine Schnittstelle ab."""\nTOKEN = "{FALSCHER_KEY}"\nprint(len(TOKEN))\n',
    "kaputt.py": '"""Hat einen Schreibfehler."""\nprint("hallo"\n',
    "sichern.sh": "#!/bin/bash\n# Kopiert die Rechnungen auf ein anderes Laufwerk.\nrsync -a rechnungen/ /Volumes/Sicherung/\n"
    'echo "Kopiert"\ndate\nexit 0\n',
    "gut.sh": '#!/bin/bash\n# Zeigt das Datum.\nset -euo pipefail\ndate "+%d.%m.%Y"\n',
    "node_modules/fremd/index.js": "eval(process.argv[2])\n",
    "notiz.txt": "Keine Skript-Datei.\n",
}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ziel = Path(sys.argv[1]).expanduser()
    if ziel.exists():
        sys.exit(f"{ziel} gibt es schon. Nichts geändert.")
    for name, inhalt in DATEIEN.items():
        datei = ziel / name
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_text(inhalt, "utf-8")
    print(f"Übungsordner: {ziel}\nErwartet beim Check: 4 rot, 1 gelb, 1 grün. node_modules darf nicht auftauchen.")
