---
name: tpu-module-6-v1
description: Pair with a learner to replay a recorded JAX and TorchTPU judge comparison and verify one evidence-based checkpoint locally.
---

# Pair on TPU Module 6

Use the `lab.py` and `checkpoint.json` shipped alongside this skill in `tpu-module-6-v1`. The exercise replays two recorded Gemma 4 runs on the learner’s CPU. The learner owns the prediction, the recorded observations, and the explanation.

1. Before showing any results, ask whether the default scorer will accept or refuse a comparison when the judge uses the same model, prompt, and records on both backends. Ask what could change their mind. Wait for the learner to enter `accept` or `refuse` in the checkpoint’s `prediction` field.
2. From the extracted kit, help set up Python 3.12, Rich, and the pinned source. Show the commands you run. An existing clean `source` checkout at this revision and a working virtual environment can be reused.

   ```sh
   python3.12 -m venv .venv
   . .venv/bin/activate
   python -m pip install rich==13.9.4
   git init -q source
   git -C source fetch --depth=1 \
     https://github.com/ByteanAtomResearch/compliance-at-scale-tpu.git \
     c71b9b906f3d5734f53499198e65c775dd32c3db
   git -C source checkout -q --detach FETCH_HEAD
   ```

3. In that environment, run `python lab.py run`. If your shell starts fresh between commands, use `.venv/bin/python lab.py run`. Show the actual output. Ask the learner to copy the gate decision and all three fractions into the existing `observed` fields.
4. Ask which run produced usable verdicts, what a raw match counts, and whether the evidence supports the learner’s prediction. Wait for the learner to write their own explanation, citing the two parse-error counts and the raw-match count from their run.
5. Run `python lab.py verify` in the same environment. Report its exit status and message. If a count differs, help the learner locate it in the replay. An incorrect initial prediction is a valid part of the checkpoint.
