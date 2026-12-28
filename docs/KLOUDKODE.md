# KloudKode Labs — release 1.0.0

## Scope
Based on alarmdev/lab-k8s-fundamentals main commit 1738b2f3c2952a9725d67a97d53ebaa48fb07ce1, which is two commits ahead of upstream 7.4. Upstream Apache-2.0 license and attribution are retained. Prior practice notes are preserved in docs/legacy-cka-practice-notes.md, outside the student content. All 18 modules remain active. CKA cluster-level tasks belong on an isolated cluster; never run them with the hosting cluster's admin kubeconfig.

This release replaces the old Python 3.8/Django 3.2 and PostgreSQL 9.6 demo with a Python 3.12/Django 5.2 LTS and PostgreSQL 16 teaching app. It keeps the resource names, port 8080, pod identity, SQLite-to-PostgreSQL transition, media volume and warpdrive setup command. Fresh sessions only: do not point the new PostgreSQL 16 pod at an old 9.6 data directory. The image is not a general-purpose production CMS. Dependencies resolve supported patch versions at build time (not a fully locked or scanned supply chain). Validate before exposing student sessions to the internet.

## Publish the new lab
1. Commit the changes on the customization branch. The two workflows are manual or PR validation; they do not deploy to any Kubernetes cluster. Push the branch.
2. In GitHub Actions enable workflows for the fork if prompted. The publish workflow must also exist on the default branch before GitHub allows workflow_dispatch. Review and merge a PR into your own main branch (not upstream) when ready. In the event the old workflow is still active on main, disable its runs while reviewing.
3. Run **Validate KloudKode frontend** first (CI builds the actual image and runs Django tests plus HTTP smoke test).
4. Run **Publish KloudKode workshop 1.0.0**. It additionally tests the PostgreSQL workflow, publishes the frontend and workshop OCI artifact, and attaches the two manifests as the Actions artifact kloudkode-deploy-1.0.0.
5. In the GitHub Packages settings, make BOTH ghcr.io/alarmdev/kloudkode-lab-k8s-fundamentals-frontend and ghcr.io/alarmdev/kloudkode-lab-k8s-fundamentals-files publicly readable for anonymous cluster pulls, or install approved registry pull credentials. Never publish credentials or learner data. Check package pull access, build results, and artifact before deployment. Treat the 1.0.0 tag as immutable: increment the release version for changes.

## Deploy test portal on srv698177
Download and unzip the Actions artifact. Verify current kubectl context and use the explicit context. Check the two files, then:
```bash
CTX=kubernetes-admin@educates
kubectl --context "$CTX" apply --dry-run=server -f workshop.yaml
kubectl --context "$CTX" apply --dry-run=server -f trainingportal.yaml
kubectl --context "$CTX" apply -f workshop.yaml
kubectl --context "$CTX" apply -f trainingportal.yaml
kubectl --context "$CTX" get trainingportal kloudkode-fundamentals-test
kubectl --context "$CTX" get pods -n kloudkode-fundamentals-test-ui
```
Portal registration is disabled; use the administrator account generated for that test portal. Retrieve credentials privately on VPS, never post them in chat. Test URL via the TrainingPortal status, normally https://kloudkode-fundamentals-test-ui.cloudlabs.guru/. The test portal has capacity 1, no reserved session. Complete all 18 modules, inspect blog title/pod name, verify SQLite -> PostgreSQL, pod replacement, scaling, read-only HTTP, authenticated editing only over trusted HTTPS, and PVC persistence. If required, address ingress TLS separately. No alteration of current HAProxy, DNS, renewal, Docker apps or existing portal resources.

To remove only the test portal after completing the test, delete its TrainingPortal first. Wait for cleanup, then delete only Workshop kloudkode-k8s-fundamentals. Do not delete existing portals or namespaces.

## Rebrand existing portals, without replacing their workshops
The script uses supported TrainingPortal spec.portal.title and spec.portal.logo (verified in Educates 3.1.0), and server-side dry-runs. The included logo is a provisional white KloudKode wordmark with a blue K, not an existing official brand logo. Replace branding/portal-logo.base64 with the base64 of your official transparent PNG as desired. The new test portal already embeds the provisional mark.

Copy this repository or just scripts/ and branding/ to the VPS and run:
```bash
CTX=kubernetes-admin@educates
python3 scripts/brand-portals.py --context "$CTX" --portal kfd-labs
# Review; patch only this portal (can reconcile/restart it):
python3 scripts/brand-portals.py --context "$CTX" --portal kfd-labs --apply
# Validate visually; then preview and apply all TrainingPortal titles/logos:
python3 scripts/brand-portals.py --context "$CTX" --all
python3 scripts/brand-portals.py --context "$CTX" --all --apply
```
Backups contain only prior title/logo values under ~/.kloudkode-branding-backup. Rollback:
```bash
python3 scripts/brand-portals.py --context "$CTX" --restore PATH_TO_JSON --apply
```

## Branding portal navigation and workshop dashboard
Theme CSS/JS is separate from portal title/logo. Inspect current theme SecretCopier sources:
```bash
python3 scripts/brand-theme.py --context "$CTX" --discover
```
Use the exact discovered theme name. The script only appends marked style and title updates to five documented theme keys; it preserves prior customizations. A shared source theme affects all its consumers.
```bash
python3 scripts/brand-theme.py --context "$CTX" --theme EXACT_THEME_NAME
python3 scripts/brand-theme.py --context "$CTX" --theme EXACT_THEME_NAME --apply
```
Inspect a new session after SecretCopier propagation. Already-running pages may be cached or require a controlled portal rollout; do not restart everything. Rollback with --restore PATH_TO_JSON --apply.
Because installer-managed defaults can be reconciled, merge branding/website-styling-values.yaml into the existing installer configuration for permanence, taking care not to replace previous theme content. The installer values fragment is NOT a Kubernetes resource and is not a full cluster configuration. Perform changes in a maintenance window, only after backup and reviewing the actual values structure and supported upgrade command. Existing custom per-portal theme secrets may override defaults.

We deliberately keep internal identifiers and upstream attributions: training.educates.dev APIs, CRDs, operator/component names, container paths, CLI, upstream copyright/license, and original upstream dependency references. Renaming those strings would break the cluster. Additional workshops may contain their own sample app branding and must be customized individually.
