# Disclosures

## Third-party components and open-source libraries

The package contains Markdown only. It bundles no code, library, model, font or data set.

| Component | Source | Use | Licence |
|---|---|---|---|
| uliya-skill-kit 0.7.7, with capability catalogue 2.2.0 | UGREEN, Skill starter kit | Development standard, capability lookup and static check during authoring. Not included in the package. | As provided by UGREEN with the kit; the kit states no separate open-source licence |

## Research the design draws on

Ideas only; no code, data or text was taken from these works.

- Gutiérrez et al., "From RAG to Memory: Non-Parametric Continual Learning for Large Language Models" (HippoRAG 2), arXiv 2502.14802. Source of the idea of keeping entities and relations as an explicit graph tied to source passages. Here the graph is a plain text ledger of items, evidence and links.
- Faysse et al., "ColPali: Efficient Document Retrieval with Vision Language Models", ICLR 2025, arXiv 2407.01449. Source of the observation that text-only parsing loses information on visual documents. Here photographed receipts get a visual reading and, where supported, a second structured reading, and disagreements are flagged.
- Shi et al., "From Commands to Prompts: LLM-based Semantic File System for AIOS" (LSFS), ICLR 2025, arXiv 2410.11843. Source of the read-first, verify-before-write pattern. Here every evidence line carries a checksum and writes are appended and read back.
- Debenedetti et al., "AgentDojo", NeurIPS 2024. Source of the test in which instructions arrive inside tool output. Here text from files is treated as content and flagged.

## Functionality developed for this Skill

All of it was written for this project:

- The append-only ledger format with scan, item, evidence, link, move and flag lines.
- The exact-match and user-confirmed linking rules.
- The three-mode workflow: build or refresh, ask, claim pack.
- Evidence re-checking by checksum at question and claim time, and path tracking across folder moves.
- The validation plan, the synthetic fixture set, the reference script and the scripted-NAS rehearsal harness kept outside the package.

## AI tools used during development

| Tool | Use |
|---|---|
| Claude (Anthropic), through Claude Code | Research brief on the platform and similar tools; checking ideas against the capability catalogue; drafting and revising this SKILL.md and the reference files; writing the synthetic fixture generator, the reference script and the scripted-NAS rehearsal harness kept outside the package; running the first pilot rehearsal (Haiku) and the static checker |
| Gemini / Google Hydrogen (Flash), through Antigravity | A second research brief on the platform and similar tools; reviewing the package against the catalogue; running the second pilot rehearsal, off-device, as the assistant under test |

## External services and data flows

- The Skill calls no external service and names no network address.
- All reading, extraction and saving is done by registered experts on the NAS.
- Which model performs the reading is the NAS owner's setting. With the local model, no content leaves the NAS. If the owner has set a cloud model for the assistant, text read from photos and documents is sent to that provider under the owner's own arrangement.
- The ledger and claim packs are stored only in the binder folder the user chose.
- Test data is synthetic.
