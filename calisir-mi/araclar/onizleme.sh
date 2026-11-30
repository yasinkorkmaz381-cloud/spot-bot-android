#!/usr/bin/env bash
# Her sahnenin %70 noktasından önizleme karesi çıkarır.
# Kullanım: araclar/onizleme.sh <Short|Long> <props.json> <cikti_klasoru> [sahne_id ...]
set -euo pipefail
COMP=$1; PROPS=$(realpath "$2"); OUT=$(realpath -m "$3"); shift 3
mkdir -p "$OUT"; cd "$(dirname "$0")/../video"
python3 - "$PROPS" "$@" <<'PY' | while read -r id frame; do
import json,sys
p=json.load(open(sys.argv[1])); only=set(sys.argv[2:])
for s in p["scenes"]:
    if not only or s["id"] in only:
        print(s["id"], int((s["start"]+0.7*(s["end"]-s["start"]))*30))
PY
  npx remotion still src/index.ts "$COMP" "$OUT/$id.jpg" --frame="$frame" --props="$PROPS" --image-format=jpeg --log=error
  echo "$id kare=$frame"
done
