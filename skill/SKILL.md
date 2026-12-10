---
name: bilingual-terminology-kb
description: Build, audit, and maintain traceable Chinese-English scientific terminology libraries with source quotes and version history.
---

# Bilingual Scientific Terminology Knowledge Base

## Read the current case

Read the case input, instructions, output contract and supplied sources. Resolve relative input paths from input.json. Follow the case's scope, network policy and output paths. An offline case uses only its supplied materials. The examples directory archives previous studies and is not evidence for the current case.

## Decide which terms to collect

1. Collect a term when original excerpts support both language forms referring to the same concept, and support a definition or operational meaning. The two forms can come from separate sources. Explain their alignment using matching conditions, quantities or use. A working translation with no source use in one language belongs in pending. State which language or concept needs evidence.
2. Use a short verbatim quote and a specific locator for each evidence row. Label what the passage actually supports: term usage, definition or bilingual mapping. A keyword-only mention can show term usage; it cannot establish a definition. Attach a definition only to a term the quote actually defines. Refer to a neighbor's separate evidence in the boundary or note. If a quote defines both terms, use separate evidence rows for each.
3. Write a short definition and the supported usage boundary. Include applicable conditions or a contrast with a neighboring concept when the supplied material supports them. Leave out unsupported thresholds, method settings, assumptions and aliases. If those details are essential to defining or distinguishing the concept, put the term in pending and identify what would resolve it.
4. Record the scope actually read, from excerpt or abstract to full text. A source card and its JSON entry are one reading. Entries for the same work_id are one work. Document missing, unread or inaccessible material and do not pad to a target count.

## Apply the requested mode

- **Build**. Cover the requested concepts from the supplied sources. Assign stable IDs to collected and pending terms.
- **Audit**. Check each legacy entry against its evidence and original passages. Preserve IDs, fix incorrect mappings and paraphrased quotes, consolidate true duplicate forms and record every change or demotion.
- **Maintain**. Preserve legacy IDs and record every request ID, outcome and evidence or access limit. List no-change decisions in the summary. Record before and after fields for revisions and merged_into when retiring a duplicate ID.

If needed, use inspect_terminology.py --input INPUT for an inventory or precheck_candidates.py --input INPUT for candidate leads and legacy anomalies. These diagnostics are optional. Read the source passages even when automatic extraction finds no matches.

## Deliver

Prepare one JSON draft using the [draft schema](references/AUDIT_AND_SCHEMA_RULES.md). Include terms, pending, evidence, changes and run_log. Record the actual tools, reading scope and unfinished work. Use input sources directly unless there is an evidence-backed update; preserve original excerpt IDs and wording.

Set PYTHONDONTWRITEBYTECODE=1 when running Python. From the Skill directory:

```bash
python scripts/build_outputs.py --input INPUT --draft DRAFT --output-dir OUTPUT --result-path RESULT
```

OUTPUT is the case output directory. RESULT is the contract result path, or OUTPUT/result.json for a standalone case. When available, the command reads /input/case.json; use --case-json only for a different case metadata path. The command writes the seven deliverables and raw snapshots, verifies structure and source links, then writes the completion result on a pass. Address reported errors and repeat; warnings are advisory. The verifier checks traceability and file contracts. Scientific equivalence remains a judgment based on the excerpts.
