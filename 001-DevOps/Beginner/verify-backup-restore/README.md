# Verify a Backup by Restoring It

Website guide: https://www.veriqtapress.com/projects/work/verify-backup-restore/

Requirements: Python 3.10 or newer; Bash or Git Bash for setup commands. No Python packages or cloud account are required. Use a fresh exercise directory and the synthetic fixture. Never use a real application directory for the deliberate fault step.

`python3 verify_copy.py EXPECTED ACTUAL` compares relative paths, entry types and file bytes. Exit 0 means matching nonempty file trees, 1 means mismatch, and 2 means invalid input. Symlinks and special files are rejected. No files are changed by the verifier.

The exercise uses ordinary directory copies and keeps an unchanged reference fixture. It does not verify file ownership, permissions, timestamps, extended attributes, database consistency, encrypted backups or an off-machine recovery process. The directories are on one machine, so this is not disaster recovery protection.

Run `python3 tests/verify.py` in this project directory. Test scenarios include matching input, equal-size changed content, missing/extra files, an empty reference, a symlink and a missing directory. Readers use separate destination names so they can inspect recovery without overwriting their working copy.

[More beginner DevOps projects](../README.md) · [DevOps collection](../../README.md)


## Check your working copy

When using a separate practice directory, pass its implementation to the checks shown in the website guide. The tests then exercise your copy rather than silently checking the reference implementation.
