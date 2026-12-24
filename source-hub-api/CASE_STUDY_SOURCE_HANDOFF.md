# Case-study Source Hub handoff

Source Hub publication is separate from publishing a manuscript, customer ZIP, lab, or purchase offer. Only reviewed public source metadata is committed here. Do not commit private notes, source files, instructor material, dissertation records, or internal evidence-control records.

## Production contract

1. Extract the complete reference register from the authoritative case-study manuscript during production.
2. Classify each reference: public publisher citation or restricted/internal record. Verify public identity and record access limitations. Preserve the full evidence register privately.
3. For public references authorized by the Research Authority, append entries to `reviewed-case-study-sources.json` using a stable case ID and source ID, public publisher URL, title, date, description, applicable PGDT lenses, evidence type, access/review status, and explicit visibility/publication approval. Use the existing government and literature manifests where appropriate. Never ingest raw private archive material.
4. Run `python source-hub-api/test_case_study_sources.py`, then the existing Pages build. The build imports public rows and checks new catalog case IDs have registered public references. Shared canonical citations reuse the existing record and receive a case label.
5. After deployment, search the live Source Hub for the case ID and reconcile its public references against the authoritative register. A case-study release is not complete until this reconciliation and the separate customer acceptance gates pass.

The real research-tool-to-intake connection is still not global. This handoff is required before catalog release; the Pages generator now automatically projects the approved manifest. The current source build's catalog guard detects a missing collection, not whether every manuscript citation was supplied. No automatic approval or direct import from private storage is authorized.

## December 24, 2026 reconciliation

- 001: nine bibliographic works from the already published complimentary reading edition (the DOI work has a second access URL in the manuscript); current live access of those links has not been independently rechecked.
- 002–004: legacy catalog exceptions; authoritative bibliographies still required; not represented as complete. Remove each exception when reconciled.
- 005–007: existing reviewed government source collections (3/25/4 rows respectively), preserved as-is; manuscript-by-manuscript completeness not yet demonstrated.
- 008: three public publisher references FUG-S01 to FUG-S03 from the checksum-matched v1.3 case-study manuscript; publisher identity checked. Three internal reference groups excluded. Source listing alone does not approve the customer package or release it.
- Today's private GTCIP intelligence is not admitted to the public site.
