#!/usr/bin/env bash
set -euo pipefail
VERSION="${1:-}"
if [[ -z "${VERSION}" ]]; then
  echo "Uso: $0 0.1.0"
  exit 1
fi
python3 - "$VERSION" <<'PY'
import json, sys
from pathlib import Path
version=sys.argv[1]
p=Path('custom_components/samsung_family_hub/manifest.json')
d=json.loads(p.read_text())
d['version']=version
p.write_text(json.dumps(d,indent=2)+'\n')
PY
git add custom_components/samsung_family_hub/manifest.json CHANGELOG.md
git commit -m "Release ${VERSION}"
git tag -a "v${VERSION}" -m "Samsung Family Hub Extended ${VERSION}"
echo "Ora esegui: git push origin main --tags"
