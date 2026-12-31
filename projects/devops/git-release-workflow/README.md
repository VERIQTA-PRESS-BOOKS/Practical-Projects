# Review, release and recover a Git change

Supporting files for the original VERIQTA PRESS follow-along guide. The website provides the explanation and steps; this folder supplies the manifest and validation script.

Create a separate practice repository from a copy of `starter/`. Do not make the exercise commits in this shared supporting repository or a workplace repository. Use Git 2.28+ and Bash on macOS, Linux or Git Bash on Windows. No account or cloud service is required for the local workflow.

Run `bash verify-release.sh` from the copied starter directory. It checks manifest field formats and duplicate fields. It does not build an application, deploy a service or establish production readiness.

Learning sequence: inspect the starting manifest; create a feature branch; update its version; inspect and record the diff; demonstrate a failing check; merge with a review record; tag the resulting source; create and revert a deliberately faulty change; document the evidence.

Expected manifest syntax: one `app_name`, one three-component numeric `version`, and one `environment` selected from development/staging/production. This simple exercise is not a complete semantic-version parser or release authorization system.

Keep credentials and personal data out of screenshots and commits. The guide’s work notes and optional images are stored locally in the reader’s browser, not submitted to this repository.
