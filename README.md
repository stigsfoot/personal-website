# nobles.page

## Edit featured work

Edit one Markdown entry to update a talk across Home and Speaking. The browser guide includes a sample entry, review links, and the steps for publishing the reviewed Firebase version. [Add a featured talk from GitHub](docs/featured-talks.md)

## Build from a clean checkout

Run the build and route checks from the root of `stigsfoot/personal-website`.

```sh
./scripts/build
python3 scripts/check-build.py
```

The build initializes the pinned theme submodule and writes the site to `dist/`. It uses Hugo **0.170.1**. On Linux x86-64 it can download the standard binary and verify its release checksum. On other platforms, install that Hugo version first. After the first build, use that Hugo version to run `hugo server` and watch local content edits. [Hugo release](https://github.com/gohugoio/hugo/releases/tag/v0.170.1)

## TPU Labs

Module 6’s walkthrough lives in `content/labs/`. The build packages `labs/tpu-module-6-v1/` as a single ZIP and Hugo puts its SHA-256 in the published URL. Run `./scripts/build` again after editing the skill, starter, or checkpoint. Firebase Hosting serves the permanent Courses redirect configured in `firebase.json`. Use the Hosting emulator below to test that redirect locally.

## Build baseline

At the start of the build restoration, the production homepage reported Hugo 0.53. The tracked homepage in `public/` reports 0.92.0. The Git history records the theme name but no revision or customized templates. The submodule pins Sustain at `3432f81f9da4cc9a2ebc9a886fbde1e374faf1c5`, a Bootstrap 3 revision whose JavaScript matches the tracked files. The Speaking page links to the original engagement archive at `/projects/`, which uses `data/projects.yml`. [Pinned theme](https://github.com/nurlansu/hugo-sustain/tree/3432f81f9da4cc9a2ebc9a886fbde1e374faf1c5)

The build reads the custom stylesheet, an older portrait, four historical articles, and their taxonomy pages and feeds from `public/`. Their paths are listed in `config.toml`. Those archived HTML pages contain their own navigation. Hugo renders the current pages, feeds, and sitemap from source. The extensionless data-stewardship manuscript returns 404 on production and is excluded from publication.

## Firebase Hosting preview

Owner PRs get a seven-day preview. To review a merged release, run **Actions → Firebase Hosting preview → Run workflow** on `master` with empty inputs. The run summary includes the source SHA, exact Firebase version and rollback reference. Feeds, the sitemap, and absolute links in archived HTML retain their production URLs. [Preview, owner publish, rollback, and setup](docs/firebase-preview.md)

For a local Hosting preview with Node.js 22 or 24, run `npx --yes firebase-tools@15.37.0 emulators:start --only hosting --project noblespage-f6bcc` after the build.
