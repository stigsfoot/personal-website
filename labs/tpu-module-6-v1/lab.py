"""Replay Module 6's published backend comparison and check a learner's observations."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


KIT = Path(__file__).resolve().parent
SOURCE = KIT / "source"
REVISION = "c71b9b906f3d5734f53499198e65c775dd32c3db"
MODULE = "06_misreported_state_torchtpu"


def replay():
    revision = subprocess.check_output(["git", "-C", SOURCE, "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise SystemExit(f"The starter needs upstream revision {REVISION}.")
    changes = subprocess.run(["git", "-C", SOURCE, "diff", "--quiet", "HEAD", "--", "05_trajectory_eval", MODULE])
    if changes.returncode:
        raise SystemExit("Use a clean checkout of the pinned Module 5 and Module 6 source files.")

    published = SOURCE / MODULE / "published" / "student_2026-11-28"
    scorer = [
        sys.executable, SOURCE / MODULE / "parity.py",
        "--left", published / "verdicts_26b_bf16_jax.json",
        "--right", published / "verdicts_26b_bf16_torchtpu.json",
    ]
    normal = subprocess.run(scorer, capture_output=True, text=True)
    if normal.returncode == 2 and "parse-error rate exceeds threshold" in normal.stderr:
        gate = "refuse"
    elif normal.returncode == 0:
        gate = "accept"
    else:
        raise SystemExit(normal.stderr.strip() or f"The upstream scorer exited {normal.returncode}.")

    # The upstream inspection mode exposes raw counts even when the default gate refuses.
    with TemporaryDirectory() as directory:
        report = Path(directory) / "inspection.json"
        subprocess.run(
            [*scorer, "--max-parse-error-rate", "1.0", "--output", report],
            stdout=subprocess.DEVNULL, check=True,
        )
        result = json.loads(report.read_text())

    def parse_errors(side):
        counts = result["per_side"][side]
        return f"{counts['parse_errors']}/{counts['parse_error_total_calls']}"

    overall = result["overall"]
    return {
        "default_gate": gate,
        "jax_parse_errors": parse_errors("left"),
        "torchtpu_parse_errors": parse_errors("right"),
        "raw_matches": f"{overall['agree']}/{overall['decisions']}",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "verify"])
    action = parser.parse_args().action
    checkpoint = json.loads((KIT / "checkpoint.json").read_text())
    if not isinstance(checkpoint, dict) or checkpoint.get("prediction") not in ("accept", "refuse"):
        raise SystemExit("First record your prediction in checkpoint.json. Choose accept or refuse.")

    observed = replay()
    if action == "run":
        print(json.dumps(observed, indent=2))
        return

    if checkpoint.get("observed") != observed:
        raise SystemExit("The observations differ from the replay. Check the gate and all three fractions.")
    explanation = checkpoint.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        raise SystemExit("Add your own explanation of what the counts mean in checkpoint.json.")
    citations = {
        f"{count}/{total}" for count, total in re.findall(r"\b(\d+)\s*(?:/|out of|of)\s*(\d+)\b", explanation)
    }
    if any(observed[key] not in citations for key in ("jax_parse_errors", "torchtpu_parse_errors", "raw_matches")):
        raise SystemExit("Cite both parse-error fractions and the raw-match fraction in your explanation.")
    print("Observations and cited counts match the replay. Your prediction and explanation are recorded.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Could not complete the lab: {error}") from error
