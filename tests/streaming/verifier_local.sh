#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir "$d/in"
python3 - > "$d/flux" <<'PY'
import json
from datetime import datetime,timedelta
for i in range(0,4501,5):
    t=datetime(2026,9,1,7,45)+timedelta(seconds=i)
    print(json.dumps(dict(code_ligne="L4" if i%3 else "N1",code_arret="A03",id_bus=i,
        horodatage=t.isoformat(),recu_a=(t+timedelta(seconds=[0,60,900,901][i%4])).isoformat(),
        montees=1+i%7,retard_s=[-60,60,61,-61][i%4])))
PY
python3 tests/streaming/controle_role4.py emit "$d/flux" | split -l 350 - "$d/in/part"
run() {
    spark-submit --master 'local[2]' src/streaming/direct.py --files "$d/in" --topic essai --root "file://$d/out" --once
    python3 tests/streaming/controle_role4.py check "$d/flux" < "$d/out/direct.json"
}
run
cp "$d/out/direct.json" "$d/before"
run
cmp "$d/before" "$d/out/direct.json"
echo 'OK reprise'
