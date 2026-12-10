"""Re-run the same structural checks on the six released artifact views."""
import json
from pathlib import Path
import tempfile

from score import load, score

root = Path(__file__).resolve().parent
originals = load(root / "fixture/materials/sources.json")["sources"]
for package in sorted(root.glob("run-*/outputs.json")):
    bundle = load(package)
    with tempfile.TemporaryDirectory() as path:
        output = Path(path)
        for filename, text in bundle["output_file_text"].items():
            (output / Path(filename).name).write_bytes(text.encode("utf-8"))
        verdict = score(originals, output)
        if verdict.get("evaluated"):
            sources = load(output / "sources.json")["sources"]
            original_scope = {source["source_id"]: source["read_scope"] for source in originals}
            same_scope = {source["source_id"] for source in sources
                          if source.get("read_scope") == original_scope.get(source["source_id"])}
            verdict["issues"] = [issue for issue in verdict["issues"] if
                                 not (issue[0] == "unsubstantiated_scope" and issue[1] in same_scope)]
            verdict["raw_exists"] = bundle["measurement"]["raw_archive_available_privately"]
        assert verdict == bundle["measurement"]["checks"], (package, verdict)
    print(package.parent.name, json.dumps(verdict, ensure_ascii=False))

