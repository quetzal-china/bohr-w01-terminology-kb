# Independent offline W01 terminology check

The study uses a newly frozen gas-adsorption case for porous solids. It covers adsorbent, adsorbate, physical and chemical adsorption, monolayer capacity, and porosity. No source excerpts or answer rows from the earlier pore-classification study were reused. The source inventory has nine records representing eight works. IUPAC Gold Book individual terms and the Chinese Wikipedia excerpts carry source attributions under CC BY-SA 4.0. The NIST record supplies only its factual keywords. Chinese Wikipedia establishes contemporary Chinese usage in this fixture. It does not provide primary academic Chinese evidence.

Each of two blocks launched three independent Codex CLI 0.174.0 sessions concurrently, one with no installed Skill, one with the historical Skill `faa7029`, and one with the candidate Skill `a3741b2`. Both Skill snapshots are identified in `experiment.json`. Each session received the same frozen inputs, prompt, gpt-6.2-sol (low), workspace-write permissions, local tools and 40-tool/20-minute limits. Web search was disabled. The default Windows sandbox rejected local commands in six initial attempts, across all arms. These attempts generated no case deliverables, were retained privately and excluded symmetrically. Both blocks reported below ran with an explicitly selected Windows sandbox backend.

| Block | Arm | Collected / pending | Quotes matching frozen origin | Wall seconds | CLI tool calls |
|---|---|---:|---:|---:|---:|
| 1 | Basic agent | 4 / 2 | 10/10 | 245.553 | 7 |
| 1 | Historical Skill | 5 / 1 | 10/10 | 208.876 | 6 |
| 1 | Candidate Skill | 4 / 2 | 12/12 | 162.140 | 4 |
| 2 | Basic agent | 5 / 1 | 11/11 | 107.309 | 6 |
| 2 | Historical Skill | 5 / 1 | 10/10 | 142.993 | 7 |
| 2 | Candidate Skill | 4 / 2 | 12/12 | 123.743 | 7 |

All six runs completed the seven required deliverables, collected the four well-supported core concepts, preserved separate roles and mechanisms, and routed keyword-only porosity to pending. One basic run and both historical runs collected monolayer capacity in the chemisorption sense with a disclosed working Chinese rendering and a limitation. The other three held it pending for Chinese attestation. Both are acceptable under the frozen rubric. The candidate included two neighbor-definition excerpts as evidence for the physical/chemical distinction in each block. The notes explain the boundary purpose, but labeling these rows as definitions of the referenced term overstates direct support. Block 2's basic arm did this for one row. The extra citations do not establish a quality gain.

The candidate was faster than the historical version in both observed blocks (46.736 s and 19.250 s faster), with two fewer CLI tool events in block 1 and a tie in block 2. Its wall-time ranking against the basic agent reversed between blocks. The benchmark gives a small local efficiency signal against the historical version and no consistent quality or efficiency gain against the basic agent. The result applies to this fixture and harness. Timing is monotonic from process launch to exit and includes service, cache, setup, and concurrent load variation. CLI tool events are deduplicated by ID. Token usage is from the completed CLI turns and is preserved in the measurement records.

`fixture/` contains the frozen prompt inputs. Each `run-*/outputs.json` contains that run's raw generated deliverable text with local path redactions, the digest of every original included file and the machine measurement. Full raw snapshots and authenticated provenance remain in the private audit. `PYTHONDONTWRITEBYTECODE=1 python verify.py` recomputes the structural metrics. Quote verification compares case-sensitive, whitespace-normalized substrings and locator equality against the frozen source. No raw session transcripts or hidden model reasoning are distributed here.
