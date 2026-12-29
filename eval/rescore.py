"""Score saved responses again after changing a verifier, without running the model."""

import json
import sys
from pathlib import Path

from common import grade, summarize, table

for name in sys.argv[1:]:
    path = Path(name)
    rows = [grade(json.loads(line)) for line in path.read_text().splitlines()]
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    report = path.with_suffix(".json")
    report.write_text(json.dumps(json.loads(report.read_text()) | {"summary": summarize(rows)}, indent=2) + "\n")
    print(f"{path}\n\n{table(summarize(rows))}\n")
