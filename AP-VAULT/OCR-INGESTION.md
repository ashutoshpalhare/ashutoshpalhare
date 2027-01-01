# AP Vault — OCR Intake Workflow

Screenshot-derived text is source material, not automatically verified truth.

## Input
Provide OCR output as `.txt`, `.md`, or `.docx` files, preferably in manageable batches. Include screenshot filenames or batch IDs when available. Keep original screenshots outside this repository by default.

## Processing stages
1. Inventory files, language, batch boundaries, and likely topics.
2. Extract individual resources, quotes, snippets, instructions, and observations.
3. Classify into the 15 vault categories.
4. Correct obvious OCR formatting errors without changing meaning.
5. Detect exact and near-duplicate items.
6. Verify uncertain names, links, dates, and technical claims where possible.
7. Flag or exclude secrets and sensitive personal information.
8. Create/update focused Markdown entries using templates.
9. Cross-link related entries and update category indexes.
10. Report imported items, duplicates, uncertainties, broken links, and exclusions.

## Confidence rules
- Never guess garbled names, URLs, commands, code, or quotations.
- Mark unclear content as **Needs review**.
- Never reconstruct missing URL characters by guessing.
- Preserve raw OCR for code when corrections may change behaviour.
- Separate facts, personal notes, and opinions.
- Preserve English, Hindi, and Marathi text where meaningful.

## Batch report
For each batch, report files/items processed, category distribution, new/updated entries, duplicates, links needing checks, OCR ambiguities, and sensitive content excluded. Describe excluded content by type, never by repeating the secret.
