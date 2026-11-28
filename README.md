# nobles.page

## Build from a clean checkout

Run the build and route checks from the root of `stigsfoot/personal-website`.

```sh
./scripts/build
python3 scripts/check-build.py
```

The build initializes the pinned theme submodule and writes the site to `dist/`. It uses Hugo **0.170.1**. On Linux x86-64 it can download the standard binary and verify its release checksum. On other platforms, install that Hugo version first. With the submodule initialized and Hugo installed, run `hugo server` to watch local edits. [Hugo release](https://github.com/gohugoio/hugo/releases/tag/v0.170.1)

## Build baseline

The live homepage reports Hugo 0.53. The tracked homepage in `public/` reports 0.92.0. The Git history records the theme name but no revision or customized templates. The submodule pins Sustain at `3432f81f9da4cc9a2ebc9a886fbde1e374faf1c5`, a Bootstrap 3 revision whose JavaScript matches the tracked files. Site templates restore the tracked bio and the engagement listings shared by `/speaking/` and `/projects/`. Both listings use `data/projects.yml`. [Pinned theme](https://github.com/nurlansu/hugo-sustain/tree/3432f81f9da4cc9a2ebc9a886fbde1e374faf1c5)

The build reads the custom stylesheet, an older portrait, four historical articles, and their taxonomy pages and feeds from `public/`. Their paths are listed in `config.toml`. Hugo renders the current pages, feeds, and sitemap from source. The extensionless data-stewardship manuscript returns 404 on production and is excluded from publication.

## Firebase Hosting preview

The project and site ID are both `noblespage-f6bcc`. Run these commands from the repository root with Node.js 22 or 24 and a Firebase identity authorized to create Hosting preview channels, upload versions, and release them to the channel.

```sh
npx --yes firebase-tools@15.37.0 hosting:channel:list --project noblespage-f6bcc --site noblespage-f6bcc
./scripts/build
npx --yes firebase-tools@15.37.0 hosting:channel:deploy phase-1-build --project noblespage-f6bcc --expires 7d --no-authorized-domains
```

Open the channel URL printed by Firebase. Repeating the deploy updates the same preview. Current page navigation and assets resolve on the preview host. Feeds, the sitemap, and absolute links in archived HTML retain their production URLs.

For a local Hosting preview, run `npx --yes firebase-tools@15.37.0 emulators:start --only hosting --project noblespage-f6bcc` after the build.
