# Declared data-interface checks

The structured contract is published as [JSON Schema](data-interface-contract.schema.json).

Proposal validation requires endpoint lists containing nonblank string object IDs. Malformed legacy endpoint data produces a failed endpoint check instead of a calculation exception; the evidence retains the original value. Endpoint existence, distinctness and component kind remain deterministic checks, not inferred repairs.

This Phase 2 increment covers the reference mission's shared payload-to-bus point-to-point data interface. An optional `Interface.data.data_contract` identifies sender and receiver using the existing endpoint IDs, declared protocol names, sender peak data rate and receiver capacity. The typed DataContract validates unit-bearing, finite, nonnegative bit rates. Blank protocol names and absent rates remain unknown. Existing interfaces are not silently assigned new limits from prose.

Checks resolve two distinct Component endpoints, verify that sender/receiver roles agree with the endpoint list, compare trimmed case-insensitive protocol names, and compare sender peak rate with receiver capacity in bit/s. Matching names are only a declared compatibility check; they do not certify a protocol implementation. A negative capacity margin fails. Missing values remain unverified. Unsupported/invalid structured evidence cannot pass. Stale dependencies take precedence over old outcomes; unaccepted objects cannot produce current verified conclusions.

The workflow writes a `VerificationItem` with `check_type=interface_consistency`, tool/version, model/interface source revisions, input contract, endpoint identities/states/revisions, per-check reasons and limitations. Its dependency relationships reference the interface and endpoints. Interface or endpoint edits invalidate the evidence transitively. Human interface edits are restricted to `data_contract`; proposal validation applies the typed schema before approval. Existing narratives, endpoints and unrelated budgets are preserved.

Calculations and baseline creation refresh checks. Selection and baseline guards recompute from current objects instead of trusting an editable status field. Shared failed or stale checks block both candidates. Unverified checks permit a conceptual baseline but are explicitly retained in `baseline-approval.data.outstanding_interfaces`. Selection depends directly on interfaces so an approved contract edit invalidates an earlier selection. Baselines keep their recorded snapshots.

The Interfaces tab shows per-interface check reasons and links to recorded evidence. Stale conclusions are hidden. Inspect an interface and choose **Edit interface data contract** to propose values; review and approve, then recalculate (automatic while the workflow is running). Existing baselines must reopen before edits. Historical snapshots without recorded checks stay unverified until a subsequent calculation records evidence.

These checks do not analyze electrical signaling, pinouts, voltage/current, packet formats, timing, endianness, backpressure, buffering, thermal or mechanical properties. Protocol-name agreement and rate allocations are owner-approved declarations. They are not automatically coupled to payload/link budgets or narrative direction/medium strings. General interface creation and topology editing remain outside this increment. No database migration or new external dependency is required.

## Draft interface control document

`GET /api/missions/{id}/interface-control` returns a self-contained printable HTML attachment. Omitting query parameters uses the current model. The workbench pins both preview and download to `?revision=N`. Baseline history supplies `?baseline_id=ID` to read the immutable, mission-scoped snapshot. Combining these selectors returns HTTP 422. Requests use the existing owner authorization. The preview runs in a sandboxed frame, and the renderer escapes model text and disables active content and external resources.

The renderer reads accepted interfaces in ID order. Stale interfaces appear as review items without their former declarations. Endpoint details come only from accepted components. The document distinguishes missing declarations from explicit zero rates and preserves the declared units. It compares recorded interface and endpoint revisions, input values and endpoint states with the selected snapshot before displaying check results. Unrelated mission revisions do not invalidate unchanged evidence. Generating the document neither recomputes compatibility nor writes a revision.
