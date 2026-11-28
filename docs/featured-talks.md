# Add a featured talk from GitHub

1. Open a talk and choose the pencil to edit it, or create a new file named for the talk, such as `reliable-agents.md`. Each Markdown file holds one talk. The lowest `weight` appears under **Start Here** on Home. Speaking lists all entries from lowest to highest. Give each talk its own weight. [Browse entries](https://github.com/stigsfoot/personal-website/tree/master/content/featured-talks) · [Edit the keynote](https://github.com/stigsfoot/personal-website/edit/master/content/featured-talks/shipping-probabilistic-software.md) · [Add an entry](https://github.com/stigsfoot/personal-website/new/master/content/featured-talks)
2. Include the title, event, weight, a short takeaway, and at least one verified resource. Use `program` or `slides` for a URL, `youtube_id` for a recording, and `transcript` if the publisher provides a transcript. A video gets a linked YouTube thumbnail automatically. To use your own cover, set `thumbnail` to its URL. For a keynote awaiting its recording, link the event program.
3. Choose **Commit changes → Create a new branch for this commit and start a pull request**. Open the PR from your branch in this repository. Owner-authored PRs get an expiring Firebase preview. Open its run summary and match the source SHA to the latest commit in the PR. Check Home and Speaking at phone and desktop widths, open the new links, and check captions in the player when available. [Pull requests](https://github.com/stigsfoot/personal-website/pulls) · [Preview runs](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-preview.yml)
4. Merge the PR. Run **Firebase Hosting preview** on `master` with the inputs empty. Review the preview of that merge commit and record its run ID and Firebase version. In **Publish reviewed Firebase version**, run `check` on those values. After Noble approves that exact release, run `publish` with the same values and open its linked execution. Verify Home, Speaking, Module 6 and the Courses redirects on the custom domain. The receipt also identifies the previous live version for rollback. [Run a preview](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-preview.yml) · [Publish a reviewed version](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-publish.yml) · [Rollback instructions](firebase-preview.md#owner-approval-and-rollback)

## Sample entry

Set `speaking_sample` on the recording you want beside the speaking invitation. Its value is the text of the link. Set `slides_label` on a talk to give its slide link a more specific label.

```markdown
---
title: "Fight AI Bias With… Bias"
weight: 30
event: "Strange Loop 2022"
youtube_id: "ia9PMo9m_lY"
speaking_sample: "Watch me speak at Strange Loop"
slides: "https://speakerdeck.com/stigsfoot/fight-ai-bias-with-dot-dot-dot-bias"
---

Measure fairness on the original training data, apply a bias mitigation technique, and measure again. Compare the results across groups to see whose outcomes changed.
```

The conference page confirms the recording ID. The cover on the site is the first slide of Noble’s deck. [Conference session](https://www.thestrangeloop.com/2022/fight-ai-bias-with-dot-dot-dot-bias.html) · [Slide deck](https://speakerdeck.com/stigsfoot/fight-ai-bias-with-dot-dot-dot-bias)
