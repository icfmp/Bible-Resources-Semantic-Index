# MACULA–LSG: maintained high-throughput cohort method

This is the **current production contract**, not a progress diary. It applies
to the from-scratch alignment tracked by [#200](https://github.com/icfmp/Bible-Resources-Semantic-Index/issues/200).
Update this document in the **same commit as every workflow or tooling improvement**:
commands, data contracts, editorial rules, checkpoints, limitations and
measured throughput must remain accurate. Record historical cohort results
and experiments in the issue and versioned decision ledgers, not here.

## Editorial invariants

- Read the original-language passage and the pinned LSG reading text in
  context; neither source may be edited. Preserve exact native word IDs,
  verse identity, French occurrence offsets, edition differences and
  versification. Work from the committed projections and their manifests.
- A colon denotes a translation correspondence; a tilde denotes only a
  grammatical/discourse attachment. Prefer the smallest useful groups;
  many-to-many and discontinuous correspondences are legitimate.
- An omitted original occurrence may be explicitly accounted for with an
  evidence note, but never counted as a lexical translation. Never attach
  unknown words to nearby tokens to reach a numerical target.
- A genuinely target-only occurrence may be accounted for as an explicit
  addition with an editorial evidence note, not a relation. Do not classify
  ordinary grammatical support or translated idioms as additions. The rule
  is symmetric with source omissions: exact positions, no overlap with any
  relation or other addition, no contribution to lexical translation coverage.
- Exact proposals from earlier **same-stream** editorial evidence are hints
  only. No legacy alignment, LSG Strong associations, Clear.Bible alignment
  or Aquifer. No automatic acceptance or contextual UBS-sense claim.
- Complete the first pass across the **entire cohort** before starting the
  second. Technical subdivisions are not separate cohorts. A reread by
  the same editor is not independent certification. The second editorial pass may be performed by the same editor in a separate critical reread of the frozen first-pass maps. When its evidence, reconstruction and applicable lexical/inventory criteria are complete, the production cohort is accepted and the next may begin. A separate reviewer is a complementary quality audit, not a mandatory third production pass; do not describe same-editor evidence as independent certification.
- Effective lexical coverage is translated distinct nouns, verbs,
  adjectives and adverbs / all distinct original occurrences of those
  categories, including omissions in the denominator. The 95% threshold
  applies to each chapter by default. Both inventories must be accounted for.
  An unmet threshold is reported, never hidden or forced. A narrowly scoped,
  explicit owner-approved linguistic exception may waive only the threshold
  for a fully reviewed chapter whose entire source and target inventories
  are accounted for. Record every nontranslated lexical ID with its existing
  contextual relation or documented omission, individual evidence, approval
  and exact numerator/denominator. No change to source text, map semantics
  or measured coverage is permitted. No automatic exception, blanket
  relaxation, or waiver of any other gate.
- The owner has [delegated exceptional linguistic decisions](https://github.com/icfmp/Bible-Resources-Semantic-Index/issues/200#issuecomment-7356494534) to the editor (2026-12-02). This permits a chapter-specific numerical exception without a new approval request only when genuinely necessary for fidelity to the sources. The editor must first examine the residual occurrences individually, establish why the threshold cannot reasonably be met without unsupported correspondences, and record the precise coverage, evidence, immutable source/review pins, explicit decision and delegation reference. The approval field must identify both the standing owner authorization and the recorded chapter-specific decision. The owner may review or revoke the delegation. This does not change the default 95% threshold or any other gate.

## Maintained tools and contracts

[macula_lsg_compact.py](../scripts/macula_lsg_compact.py) remains the original
single-chapter packet/token/ordinal helper. The cohort layer
[macula_lsg_cohort.py](../scripts/macula_lsg_cohort.py) reuses its source paths,
Unicode token offsets and ordinal resolution. Do not fork a second set of
tokenization or map semantics. The cohort commands support Hebrew WLC/LSG and have an authored Greek
SBLGNT/LSG adapter (execution validation pending). Select consecutive
chapters in one language only; language is inferred from the explicit
27-book OSIS-to-MACULA Greek code table. Greek projection rows are preserved
as stored, but packet ordinals are reconstructed by sorting the native
`BOOK chapter:verse!ordinal` references, not XML traversal order. Invalid
book/chapter references, duplicate IDs/ordinals, gaps and unknown classes
fail closed. The Greek lexical denominator uses the native classes
`noun`, `verb`, `adj`, `adv`; other recognized classes are accounted for
but do not inflate it. Greek plans pin the Greek manifest and exact source
blobs. No Hebrew plan or ledger migration is required. Greek ledger output
explicitly declares `language: "greek"`, uses `greek`, `greek_units`, and
`greek_id` where the Hebrew contract uses its corresponding names, and
includes both Greek attributions and the underlying SBLGNT license witness.
The shared decoder uses the original internal relation representation.
Greek candidate banks are disabled until a language-specific bank contract
exists. Greek raw-source publication validation is not implemented; the
existing validator explicitly refuses Greek ledgers. The same editorial
routing and two-pass gates apply.

The commands below are run from a repository checkout. Use a fresh local
scratch directory (for example /tmp/brsi-cohort). Keep text-bearing packets
local; the Git-tracked evidence consists of identifiers, ordinal maps,
source pins, editorial notes and progress receipts. Do not publish packets
or restricted dictionary/source-derived fields.

### 1. Prepare once, for the complete cohort

Inspect the working branch, issue, previous checkpoint and source manifests.
Choose consecutive canonical LSG chapter scopes. Example for the current
20-chapter cohort, after checking the proposed native-to-target routing:

    python3 scripts/macula_lsg_cohort.py plan Josh.11-24 Judg.1-6 \
      --confirm-identity --out /tmp/brsi-cohort/plan.json

Identity is an explicit editorial choice, not a result inferred from equal
verse counts. Where native and LSG numbering differ, use --routing instead.
The routing JSON contains native_chapters (if different from target chapter
scopes), identity_default (true only for explicitly selected unchanged
references), and routes (native verse reference -> target verse reference).
For example, the known Deuteronomy boundary can be expressed by mapping
Deut.28.69 to Deut.29.1 and Deut.29.1–28 individually to Deut.29.2–29.
Do not rely on an undocumented automatic shift. Shared target boundaries
are permitted; an unexplained missing target inventory is rejected.
For a native verse whose disjoint word ranges belong to different target
chapters, use explicit `split_routes` instead of a whole-verse route:
`{"split_routes":{"Book.1.9":[{"native_ordinals":[1,4],"target":"Book.1.9"},{"native_ordinals":[5,8],"target":"Book.2.1"}]}}`
(illustrative). Each declared partition must cover the original verse's
entire ordinal inventory in order, without gaps or overlaps, and must
name distinct existing target verses in the same book. The plan retains
the original verse identity and source pins. Internal decision keys such
as `Book.1.9#5-8` refer to that original slice; H ordinals in its packet
and map are local to the slice (1–4), while reconstructed relations use
the original native IDs unchanged. All slices must be drafted and reviewed.
Reports distinguish original native verse counts from decision segment
counts when split routing is used. Scopes for packets remain native scopes.
The ledger remains chapter-scoped: a partial source segment has optional
`native_ordinals: [first,last]` with a single native and target verse.
The raw-source validator verifies that slice against exact XML word order;
the cohort plan guarantees the cross-ledger partition. This implementation
and its regression fixtures are authored, not Python-execution-validated.
A single relation spanning different target chapters remains unsupported;
do not split a semantic group merely to make it fit.
For an entire LSG verse genuinely absent from the pinned native source,
declare `target_only` in the routing JSON as a mapping of full target
references to nonempty editorial evidence notes. Review the source and
target before declaring the gap, including neighboring verses and the
native source witness; do not infer a gap from numbering alone. The plan
pins this decision, displays it in both pass packets, and rejects overlap
with a native route or any unexplained target reference. A wholly
target-only chapter remains outside this contract (no native anchor).
No synthetic native rows are created.

For Greek, absent SBLGNT verses present in LSG require explicit target-only evidence; never manufacture a native ID or borrow a neighboring verse. Check the original and neighboring passages before making that declaration.

The plan locks both manifest blobs, the chapter projection Git blobs,
the LSG prose digests, the original MACULA blobs and the exact native
reference routing. The plan is rechecked against local source files on
every subsequent command. It does not mark any chapter aligned.

Generate a compact packet for unprocessed rows:

    python3 scripts/macula_lsg_cohort.py prepare /tmp/brsi-cohort/plan.json \
      --bank work/macula-lsg-numbers-021-deuteronomy-004-candidate-bank.json \
      > /tmp/brsi-cohort/first-pass.txt

Use --scopes Josh.11-15 etc. only to limit the displayed packet size.
Keep the same plan across all technical groups. H/F (Greek G/F) are numbered native
and French occurrences; C? lists unaccepted exact proposals, with the
1-based bank entry ID. French punctuation is retained in the packet.
The packet header identifies the plan, draft and optional candidate bank.

### 2. First pass: submit maps, not reconstructed JSON ledgers

Review each entire source/target verse pair. Enter compact decisions as a
JSON object keyed by native verse reference. Examples (illustrative, not
assertions about the biblical text):

    {
      "Josh.11.1": "1:2;2-3:1;4~2",
      "Josh.11.2": {
        "map": "1:1;2:3-4;3~2",
        "omissions": [{"ordinals": "4", "note": "Explain the source omission."}]
      }
    }

For target-only material, a decision row may contain `"additions":
[{"ordinals": "3", "note": "Explain why this target token has no source equivalent."}]`.
The ordinals use the same routed French verse convention as relation targets,
including explicit cross-verse positions. The ledger stores an optional
`additions` array of `{french: [[verse, ordinal, start, end], ...], reason:
"added_in_target", note: ...}` entries. Both the cohort layer and raw-source
validator reject missing evidence, invalid offsets, duplicate positions and
any overlap with relations. Earlier ledgers remain valid without this field.
The report counts explicit additions separately from unaccounted French tokens;
relation statistics are unchanged. This extension is implemented, not yet
execution-validated by Python or the raw-source validator.

Ordinals are 1-based; commas indicate discontinuous occurrences and hyphens
inclusive ranges. A target such as 2.3-4 identifies tokens in verse 2 of
the **routed LSG chapter**. Cross-chapter routing of complete native verses and explicit disjoint
native slices is supported by the plan contract; an individual relation
spanning two target chapters is not represented by the chapter ledger
contract. Stop and record such a case instead of flattening or guessing. For declared target-only verses, the
reconstructor generates standalone additions for all exact French token
positions, with the pinned evidence note. The ledger records
`target_only_verses` (target verse number as a string → evidence note).
The raw-source validator requires the declaration to cover exactly the
gaps between or outside native segments, with no relation into the
declared verses and complete nonoverlapping addition coverage. These
tokens do not increase lexical translation coverage. This generic
extension and its regression fixtures are authored but not execution-validated.

Accumulate new decision files without rewriting previously completed maps:

    python3 scripts/macula_lsg_cohort.py draft /tmp/brsi-cohort/plan.json \
      --decisions /tmp/brsi-cohort/group-01.json \
      --out /tmp/brsi-cohort/draft-01.json

For a later group, add --base /tmp/brsi-cohort/draft-01.json and choose a new
output file. Duplicate first-pass rows fail closed. Use --draft on prepare
to skip already drafted verses. Bounds, duplicate relations and explicit
omissions are checked; a draft is allowed to have unresolved occurrences.

Resume the current interrupted cohort without redoing Joshua 11–12:

    python3 scripts/macula_lsg_cohort.py draft /tmp/brsi-cohort/plan.json \
      --legacy work/macula-lsg-joshua-011-compact-manual-01.json \
      --legacy work/macula-lsg-joshua-012-compact-manual-01.json \
      --out /tmp/brsi-cohort/draft-01.json

Legacy import checks exact projection and native blob identities and target
routing, imports only manual_map rows, and does not convert an unresolved
ordinal into an accepted omission. A partitioned legacy row is rejected
unless `--skip-partitioned-legacy` is explicitly supplied. In that case
supply separate slice-local decisions with `--decisions`, preserving the
frozen original row and reviewed evidence as migration provenance; no
automatic ordinal renumbering or editorial acceptance occurs. In particular, Josh.12.4 remains to be
decided editorially. Keep the existing cohort checkpoint and candidate
preparation files; they are not review evidence.

### 3. Second pass: review every verse, record only differences

Freeze the complete first-pass draft. Do not reconstruct every ledger or
repeat every unchanged map. Generate compact H/F/A lines (source, target,
initial/effective alignment); --pairs additionally resolves the displayed
relation groups into text when useful, especially for difficult idioms or
cross-verse relations. --scopes controls packet size, not cohort size.

    python3 scripts/macula_lsg_cohort.py audit /tmp/brsi-cohort/plan.json \
      --draft /tmp/brsi-cohort/draft-final.json \
      > /tmp/brsi-cohort/audit.txt

Create a review envelope bound to the exact plan and immutable draft:

    python3 scripts/macula_lsg_cohort.py review-template /tmp/brsi-cohort/plan.json \
      /tmp/brsi-cohort/draft-final.json --out /tmp/brsi-cohort/review-01.json

The editor fills reviewed with the **explicit references actually reread**
and corrections with replacement maps **only for changed rows**. Optional
notes are restricted to significant editorial issues. A map-only replacement
retains previous omission/addition evidence and notes; to remove a previously recorded
omission, supply an explicit empty omissions array with the corrected map.
Never prepopulate reviewed or infer it from missing corrections.

Multiple envelopes may be prepared without repeating earlier work. Supply
them in order with --review on audit, report and finalize. Use
--skip-reviewed on audit to display only remaining rows. Repeated reviewed
references, changes without review, no-op corrections, unknown references
and stale draft or plan hashes are rejected. After initial review, an
explicit amendment may correct a previously reviewed row: add
amends_effective_sha256 from the preceding report, list only the previously
reviewed corrected references and give the changes. The preceding effective
digest must match exactly. Preserve all earlier deltas; no silent rewrite.

### 4. Rebuild and inspect once for the cohort

    python3 scripts/macula_lsg_cohort.py report /tmp/brsi-cohort/plan.json \
      /tmp/brsi-cohort/draft-final.json --review /tmp/brsi-cohort/review-01.json

Add further --review arguments for additional batches. The report lists
drafted/reviewed/corrected counts, missing original IDs and French tuples,
omissions, additions, relation-kind counts and per-chapter lexical coverage. The
effective digest and review envelope digests make replay auditable.
It is an integrity report, not a substitute for reading the sources.

    python3 scripts/macula_lsg_cohort.py finalize /tmp/brsi-cohort/plan.json \
      /tmp/brsi-cohort/draft-final.json --review /tmp/brsi-cohort/review-01.json \
      --out /tmp/brsi-cohort/rebuilt

Finalize refuses an incomplete first/second pass or any chapter with
unaccounted occurrences or below 95% lexical coverage without a valid explicit
owner-approved exception. Both report and finalize accept an optional
`--lexical-exceptions /path/to/approval.json`. The JSON envelope has
`schema_version`, `plan_sha256`, `effective_sha256`, and `exceptions`
(a mapping of canonical chapter scopes to approval records). Obtain both
digests from the report of the exact reviewed maps. Each record contains
`approval` (nonempty owner authorization reference), integer `translated`
and `lexical` counts, and `occurrences` (one entry per nontranslated lexical
ID, with `hebrew_id` (Greek: `greek_id`), `reason` equal to `contextual` or
`omitted_in_target`, and nonempty `note`). Reject stale digests or counts,
unknown scopes, duplicate or incomplete evidence, unnecessary exceptions,
and any incomplete review or inventory. Reports and ledgers retain the
exception record separately from the unchanged statistics. The CLI validates
the supplied record, not the authenticity of the owner's authorization;
retain the actual approval in the project history. Connector-only
reconstruction binds the same evidence to immutable source/review blobs
and a versioned receipt. This extension and regression coverage are authored,
not Python-execution-validated. Finalize reconstructs
identifier-only chapter ledgers, target offsets, native segments, coverage
and reverse-lookup consistency; it retains effective maps and report.
Outputs are staged candidates for editorial acceptance, not publication.
No source, tracked ledger, issue or branch is edited by the CLI itself.

The existing [raw-source validator](../links/alignments/macula-lsg/validate_chapter.py)
remains a separate gate; exact OSIS bytes, upstream MACULA XML, the UBS bridge
and individual dictionary senses must not be certified from projection checks
alone. Greek adapter execution validation, general cross-target-chapter relations, raw-source
publication validation and independent editorial review remain pending.

### 5. Persist and resume

Use the working branch specified in #200. Accumulate ordinal decisions in
temporary Git blobs or a local scratch directory and keep intermediate tree
SHAs when needed. Group one cohort's completed ledgers, plan, immutable draft,
review envelopes and receipt in a single commit; keep original decisions
and amendments. Verify the branch head before writing and after committing.
Record a durable partial checkpoint if interrupted; never mark it complete.
Synchronize issue checkboxes only when the corresponding editorial pass
and criteria are actually satisfied. No intermediate PR, automated chapter
test run or publication. Publication is owner-approved separately (#62).

If working through GitHub-only tools rather than a shell, the same contracts
apply: fetch compact source groups, persist maps/deltas rather than full
text, retain tree receipts, and do not claim a Python command or validation
ran unless it actually ran. The CLI must be executed in an environment with
the checkout before relying on its output. Connector limitations are
technical subdivision limits, not editorial progress.

For connector-only reconstruction, bound each orchestration request to a
small technical group (normally 3–4 chapters; keep any shared target
boundary together). Resolve immutable draft/source/review blobs once per
group, cache repeated draft blobs within that request, and produce final
ledger blobs directly. Collect the resulting path/SHA and recomputed
inventory receipts before creating the single cohort tree and commit.
Do not repeat a successful reconstruction because a later group fails.
A connector request must never attempt to fetch every source and upload
every ledger for a large cohort in one call. This is a fallback for
connector execution limits, not a replacement for the maintained Python
CLI or a claim of end-to-end equivalence.

## Throughput and continuous improvement

Measure actual work, separately for both passes: native verses read,
manual rows written, rows corrected, chapter count, coverage, source
inventory and residual anomalies. Record actual completed rows and cohort
size, not source loading or candidate generation as editorial progress.
Prefer one source read per group, compact packets, unchanged-map omission,
one reconstruction and one final commit. Never trade semantic precision
for a higher throughput figure.

Each change to the method requires:
1. an updated current contract here and links to the maintained code;
2. regression coverage for new tooling, including negative/fail-closed cases;
3. a factual record of what was implemented, actually executed and verified,
   what remains pending, and any change in observed throughput in #200.

The initial cohort CLI has authored regression coverage in
[tests/test_macula_lsg_cohort.py](../tests/test_macula_lsg_cohort.py).
Under the current direct-commit/no-intermediate-automated-tests decision,
execution and real-corpus end-to-end equivalence remain pending. Do not
describe the new CLI as production-validated until those checks actually
pass; retain the prior reviewed maps and original raw-source validator.
