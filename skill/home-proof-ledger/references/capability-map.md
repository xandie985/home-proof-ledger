# Capability map

Checked against the public capability catalogue, structure version 2.2.0, shipped with uliya-skill-kit 0.7.7. The parent Skill names only the expert; the expert chooses the action. The actions below are the ones each step is expected to need, listed so that reviewers can check feasibility.

| Step | Expert | CLI | Actions expected | Data effect | Approval in catalogue |
|---|---|---|---|---|---|
| Find and read the ledger | `file-agent` | `ug-filesystem` | `find`, `stat`, `cat` | read | none |
| List source files with checksums | `file-agent` | `ug-filesystem` | `ls` or `find`, `stat`, `sha256sum` | read | none |
| Read images | `photo-agent` | `ug-photo` | `vision-ocr`, `vision-vlm`, `meta` | read | none |
| Read documents | `document-agent` | `ug-document` | `extract`, `metadata` | read | none |
| Second reading of receipt photos | `document-agent` | `ug-document` | `extract` | read | none |
| Create the ledger | `knowledge-agent` | `ug-knowledge` | `save-text` | state change | workflow |
| Append to the ledger | `file-agent` | `ug-filesystem` | `echo` in append mode | state change | gateway |
| Re-check evidence, tell a moved file from a copy | `file-agent` | `ug-filesystem` | `stat`, `sha256sum` | read | none |
| Save a claim pack | `knowledge-agent` | `ug-knowledge` | `save-text` | state change | workflow |

## Call volume

In the catalogue, `sha256sum`, `vision-ocr` and `vision-vlm` each take one file per call, while `meta` and `extract` accept several. A listing at the 40-file limit therefore means up to 40 checksum calls by `file-agent`, and each image means two calls by `photo-agent`. The workflow processes at most 12 new files per run, sends images in batches of at most 10, and asks again only for checksums that did not come back.

## What the Skill does not use

- No album creation, file moves, renames, deletions or tags. Source files are only read.
- No knowledge search index. The ledger is read by its known path, so answers do not wait for indexing.
- No media, music or surveillance capability.
- No scheduling: the catalogue has none, so refreshes happen only on request.

## Permissions and model

- The user who runs the Skill needs read access to the source folder and write access to the binder folder.
- Reading and extraction use whichever model the NAS owner has set for the assistant. The design assumes the local model.
