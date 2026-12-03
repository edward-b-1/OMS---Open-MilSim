# Website and release process

**Development draft.** Building the website does not establish the content as reviewed. All page banners and record statuses remain in force after publication.

## Validate and preview

Install the tested dependency set from `requirements.lock.txt` in a virtual environment. Regenerate assessments and the publication register after editing their canonical records, then run both generators with `--check`, the tests and the strict MkDocs build. Use `python -m mkdocs serve` to preview locally. The generated site is in `site/` and is not committed.

## GitHub Pages

The repository includes a manually triggered Pages workflow. After review and merging the desired content to `main`, choose **GitHub Actions** as the Pages source in repository settings. Run **Publish draft handbook** from `main`. The workflow validates, builds, uploads the site and deploys through the `github-pages` environment. A branch guard prevents publishing another branch. Verify the Actions result and the actual site URL before recording publication as successful.

The workflow alone does not enable repository hosting. No deployment or Pages configuration change is implied by adding it. The expected URL is configured in `mkdocs.yml`; verify it after deployment. Reference: [GitHub's custom Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Stable and PDF releases

Complete the [review gates](release-checklist.md) before a stable tag. Update `VERSION`, the changelog and all affected competency record versions, retain review evidence, and create versioned publication artefacts from the exact commit. A draft website may be published while clearly labelled draft; a stable standard needs independent approval. PDF tooling remains deferred until content and layout can be reviewed as a fixed release artefact.

## Dependencies

`requirements.txt` states direct compatibility ranges; `requirements.lock.txt` records the tested complete environment. To update, resolve the ranges in a clean Python 3.12 environment, freeze the resulting set, run all validation and review the change. Do not treat an old lock file as a permanent maintenance guarantee. The current MkDocs Material build emits a vendor end-of-life notice; review the supported publication stack before its maintenance period ends.
