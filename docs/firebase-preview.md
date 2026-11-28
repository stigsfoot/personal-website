# Firebase Hosting previews and releases

Owner-authored pull requests from this repository receive a seven-day preview on `pr-N`. The dispatcher runs from the base branch and sends only the PR number. The trusted workflow on `master` resolves the open PR’s author, source repository, target branch and exact head SHA. A separate read-only runner checks out that SHA, builds it and uploads `checked-site`. The deploy runner checks the current source and the artifact ID and originating run, downloads the static files, and uses the Hosting configuration on `master`. The run summary links the preview and records its source commit, Firebase version, and the current live rollback reference. [Preview runs](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-preview.yml)

To request another preview, dispatch **Firebase Hosting preview** on `master` with the PR number. Leave the number empty to preview merged `master` on `manual-preview`. After merging, verify the preview of the actual merge commit. [Run a preview](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-preview.yml)

## Owner approval and rollback

1. Open the successful merged-master preview, inspect the public pages and download, and record the preview run ID, full commit, Firebase version and previous live version. The run retains these values in the `firebase-release-<attempt>` artifact.
2. In **Publish reviewed Firebase version**, choose `master` and `check`, then enter the preview run ID and the exact preview version. This operation reads the live and preview pointers. Review the linked execution under **Firebase Hosting preview**. [Owner release form](https://github.com/stigsfoot/personal-website/actions/workflows/firebase-publish.yml)
3. Obtain Noble’s approval for that commit and version. Submit the same form with `publish`. Only the repository owner can authorize an operation. The form records the selected version and dispatches the existing Google-trusted workflow. The executor checks the owner’s run, its immutable request, the successful master preview, the commit, and both Firebase release pointers. It creates the live release directly from the approved version. Its summary records the previous and new live release IDs. [Firebase release API](https://firebase.google.com/docs/reference/hosting/rest/v1beta1/sites.channels.releases/create)
4. Verify Home, Speaking, Module 6, and both course redirects on the custom domain. Compare served files with `checked-site` from that preview. [Live site](https://nobles.page/)
5. For an owner-approved rollback, select `rollback` in the same form. Enter the original master preview run ID and its **previous live version**. The workflow checks that the corresponding promotion is still live before restoring that exact version. Verify the restored site. For older receipts outside GitHub artifact retention, the Firebase Hosting console retains its available release history. [Hosting release history](https://console.firebase.google.com/project/noblespage-f6bcc/hosting/sites/noblespage-f6bcc)

The preview and executor share the original `workflow_dispatch` identity on `master`. The owner form and PR dispatcher have no Google credentials. The owner form uses `actions: write` to dispatch the executor. The executor uses `actions: read` to validate both runs and retrieve their artifacts. The PR source check also needs `pull-requests: read`. Only the trusted Firebase jobs request GitHub OIDC tokens.

## Access

| Principal | Scope and grant | Purpose |
| --- | --- | --- |
| GitHub build job | `contents: read` | Check out the dispatched commit. |
| GitHub preview job | `contents: read`, `id-token: write` | Read that commit's Hosting configuration and request the GitHub OIDC token. The artifact comes from the same run. |
| Federated repository principal | `roles/iam.workloadIdentityUser` on the dedicated service account | Mint an access token for that account through the IAM Credentials API. |
| Preview service account | `roles/firebasehosting.admin` on project `noblespage-f6bcc` | Read the project and Hosting site with `firebase.projects.get`, `firebasehosting.sites.get`, and `firebasehosting.sites.list` for default-site discovery. The CLI uses `firebasehosting.sites.update` for publishing. |
| Preview service account | `roles/serviceusage.serviceUsageConsumer` on the same project | The CLI checks Hosting API enablement with `serviceusage.services.get` and charges the request to the project with `serviceusage.services.use`. |

Firebase Hosting's write permission also permits live releases. The Google trust condition below limits who can impersonate the account. The trusted workflow fixes the site, separates preview channels, and verifies owner approval for live writes. Protect changes to the workflow and `firebase.json` on `master` with owner review. A live release requires a separate owner-approved operation. [Hosting IAM permissions](https://firebase.google.com/docs/projects/iam/permissions#hosting) · [Firebase CLI preview command](https://github.com/firebase/firebase-tools/blob/v15.37.0/src/commands/hosting-channel-deploy.ts)

## One-time owner setup

Run the blocks in one Bash session with an authenticated Google Cloud CLI. The operator needs project lookup (`resourcemanager.projects.get`). The setup commands use `roles/serviceusage.serviceUsageAdmin` to enable APIs, `roles/iam.workloadIdentityPoolAdmin` to create the pool and provider, `roles/iam.serviceAccountAdmin` to create the account and set its IAM policy, and `roles/resourcemanager.projectIamAdmin` to bind project roles, or equivalent permissions. If resuming a partial setup, check the existing provider condition and account bindings before reusing those resources. [Google deployment pipeline setup](https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines)

```bash
set -euo pipefail
project=noblespage-f6bcc
number=$(gcloud projects describe "$project" --format='value(projectNumber)')
pool=nobles-hosting-preview
account="nobles-hosting-preview@$project.iam.gserviceaccount.com"
pool_path="projects/$number/locations/global/workloadIdentityPools/$pool"

gcloud services enable --project="$project" serviceusage.googleapis.com \
  cloudresourcemanager.googleapis.com iam.googleapis.com iamcredentials.googleapis.com \
  sts.googleapis.com firebase.googleapis.com firebasehosting.googleapis.com
gcloud iam service-accounts create nobles-hosting-preview --project="$project" \
  --display-name="nobles.page Hosting previews"
gcloud iam workload-identity-pools create "$pool" --project="$project" \
  --location=global --display-name="nobles.page Hosting previews"
```

Keep this pool dedicated to its single provider. The binding below applies across the pool. GitHub's immutable IDs identify the repository (`179413814`) and owner (`573826`). The provider also checks the event, branch ref, and exact workflow file and ref. [GitHub OIDC claims](https://docs.github.com/en/actions/reference/security/oidc)

```bash
mapping="google.subject=assertion.sub,attribute.repository_id=assertion.repository_id"
mapping+=",attribute.repository_owner_id=assertion.repository_owner_id,attribute.ref=assertion.ref"
mapping+=",attribute.workflow_ref=assertion.workflow_ref,attribute.event_name=assertion.event_name"

gcloud iam workload-identity-pools providers create-oidc github \
  --project="$project" --location=global --workload-identity-pool="$pool" \
  --display-name="GitHub manual Firebase preview" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="$mapping" \
  --attribute-condition="assertion.repository_id == '179413814' &&
    assertion.repository_owner_id == '573826' &&
    assertion.event_name == 'workflow_dispatch' &&
    assertion.ref == 'refs/heads/master' &&
    assertion.workflow_ref == 'stigsfoot/personal-website/.github/workflows/firebase-preview.yml@refs/heads/master'"

gcloud iam service-accounts add-iam-policy-binding "$account" --project="$project" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/$pool_path/attribute.repository_id/179413814"
for role in roles/firebasehosting.admin roles/serviceusage.serviceUsageConsumer; do
  gcloud projects add-iam-policy-binding "$project" --condition=None \
    --member="serviceAccount:$account" --role="$role"
done
```

Set the one non-secret **GitHub Actions repository variable** to the provider's full resource name, which contains the numeric Google project number. The GitHub CLI command below needs repository Variables write access. The workflow fixes the service account email. GitHub supplies the short-lived identity at dispatch time, so Codex Cloud needs no Firebase credentials or settings. [Repository Actions variables](https://github.com/stigsfoot/personal-website/settings/variables/actions)

```bash
gh variable set FIREBASE_PREVIEW_WIF_PROVIDER --repo stigsfoot/personal-website \
  --body "$pool_path/providers/github"
```

## Verify the first run

1. After the workflow is merged and the IAM bindings have propagated, record the current live release in the Firebase Hosting console. In GitHub, choose **Actions → Firebase Hosting preview → Run workflow → master**, or run `gh workflow run firebase-preview.yml --repo stigsfoot/personal-website --ref master`.
2. Open the resulting run. Confirm the build and route checks passed before the preview job started. Its summary should contain a `noblespage-f6bcc--manual-preview-…web.app` link and Firebase's expiry time. Open the homepage and `/speaking/` on that host.
3. To verify the published bytes, substitute the run ID and URL from that same run below. Run the comparison before another dispatch updates the shared channel.

   ```bash
   check_dir=$(mktemp -d)
   gh run download RUN_ID --repo stigsfoot/personal-website -n checked-site -D "$check_dir"
   curl -fsSL 'PREVIEW_URL/' -o "$check_dir/served-home.html"
   cmp "$check_dir/index.html" "$check_dir/served-home.html"
   ```

4. In Hosting, confirm the new release is on `manual-preview`, the expiry is about seven days away, and the live release still matches the one recorded before dispatch. [Hosting dashboard](https://console.firebase.google.com/project/noblespage-f6bcc/hosting/sites/noblespage-f6bcc)
