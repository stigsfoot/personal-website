---
title: "Labs"
layout: overview
---

Courses and hands-on modules for testing how AI systems behave.

## Start here on your laptop

Compare two runs of the same AI judge and decide whether you’d approve the switch. You can start with [Module 6]({{< relref "/labs/tpu-module-6" >}}). The lab is free and runs locally with Git and Python 3.12 using recorded TPU results.

## Responsible AI evaluation on Cloud TPU

The series starts with a single model response. By Module 6, you’ll use the record of an entire run to decide whether you can trust the judge.

1. [Environment setup](https://github.com/ByteanAtomResearch/compliance-at-scale-tpu/tree/c71b9b906f3d5734f53499198e65c775dd32c3db/01_setup) — get vLLM running on a Cloud TPU.
2. [Offline batch evaluation](https://github.com/ByteanAtomResearch/compliance-at-scale-tpu/tree/c71b9b906f3d5734f53499198e65c775dd32c3db/02_offline_batch) — use Gemma to check a batch of model responses for responsible AI issues.
3. [Online API server](https://github.com/ByteanAtomResearch/compliance-at-scale-tpu/tree/c71b9b906f3d5734f53499198e65c775dd32c3db/03_online_server) — send individual and concurrent requests to a running judge.
4. [Integration demo](https://github.com/ByteanAtomResearch/compliance-at-scale-tpu/tree/c71b9b906f3d5734f53499198e65c775dd32c3db/04_integration_demo) — turn the results into a compliance report.
5. [Trajectory compliance evaluation](https://github.com/ByteanAtomResearch/compliance-at-scale-tpu/tree/c71b9b906f3d5734f53499198e65c775dd32c3db/05_trajectory_eval) — check the actions an agent took to reach its final answer.
6. [Misreported state on TorchTPU]({{< relref "/labs/tpu-module-6" >}}) — replay a judge migration on your laptop and decide whether the two backends can be compared.

The Module 6 walkthrough, agent skill, starter, and local verifier are free. Hosted workspaces and grading are planned for a future paid subscription.

## Courses on Udacity

I’m one of the instructors for these programs. Each course page includes the syllabus and enrollment options.

- Learn how agents plan work, use tools, and fit into a business workflow. [Agentic AI Fluency](https://www.udacity.com/course/agentic-ai-fluency--cd14380)
- Practice defining requirements and building a roadmap for an AI product. [AI Product Manager](https://www.udacity.com/course/ai-product-manager-nanodegree--nd088)
- Build agent workflows with Google’s Agent Development Kit and Vertex AI. [Google Agentic AI Engineer](https://www.udacity.com/course/google-agentic-ai-engineer--nd906)
