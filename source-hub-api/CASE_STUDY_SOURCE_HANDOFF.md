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

## December 31, 2026 — Case Study 009

- 009: 28 numbered public bibliography works in the reviewed professional edition (references pp. 34–36), registered as CASE009-S01–S28. The first report entry preserves both third-party mirror locators; the interdependent networks study preserves the final DOI and the appraised author-preprint locator. No copies, restricted research, instructor-only material, or private records are included.
- Targeted publisher/locator rechecks are recorded per row. They establish only observed identity metadata, not independent full-text appraisal or source authenticity; inaccessible locators remain labeled as such. The 20 November Microsoft report is available through two unauthenticated third-party mirrors; the 18 December revised report body is not obtained. The rolling PennO365 feed does not independently verify historical extracts. Three publisher headline variants are explicitly reconciled with the manuscript wording. Foundational books and final interdependent-networks article retain appraisal limits.
- This registration supplies public bibliographic metadata only; it does not establish independent scientific acceptance, incident-cause verification, or validation of the decision-assurance method.

## December 31, 2026 — Case Study 011

- 011: All 56 numbered references from CS011 v1.4 (pp. 48–51) were matched to the 56 exact PDF hyperlink destinations and the corresponding source register. Registered as CASE011-S01–S56; citation metadata/link only, no full-text copies, restricted/internal evidence, or protected materials.
- Three published works are reused rather than duplicated: S03 Andrew Witty’s testimony (CS006; same URL), S37 NIST SP 800-207 and S50 NIST SP 800-61 Rev. 3 (CS001; existing official NIST URL, with original CS011 DOI alternate preserved in manifest). Fifty-three distinct new works and three case associations. As observed in the live public fallback catalog before deployment, 164 unique normalized URL rows existed. Expected count after these additions is 217 if otherwise unchanged.
- Consultation mode and appraisal limits are taken from the public edition. This registration does not independently certify publisher access, human review, full-text appraisal, scientific acceptance, or any proposed method. Existing legacy exceptions for CS002–004 and all earlier records remain untouched.

## January 1, 2027 — Case Study 010, The Identity Trap

- 010: All 42 printed bibliography entries in the approved professional edition v1.2.1 (pp. 35–37; customer ZIP SHA-256 `5010caebce85e21721d91d28f5d39aa3bde9a1d8e645c59e5b28e19951848b86`) were matched in order to 42 distinct embedded PDF hyperlink destinations and the edition's source register (Appendix B, pp. 40–44). Stable CASE010-S01–S42 identifiers from the production register are preserved; the corresponding printed reference number is recorded in each new manifest description. Where a canonical URL differs from the manuscript link, the manifest retains both under the same association.
- Seven shared works reuse existing canonical links, rather than creating duplicate records: CASE010-S01 MITRE ATT&CK (CASE011-S10); S02 RFC 4949 (CASE011-S31); S22 The Confused Deputy (CASE011-S17); S26 NIST SP 800-53 Rev. 5 (CASE011-S36); S28 NIST SP 800-61 Rev. 3 (CASE001-S05/CASE011-S50); S30 RFC 8693 (CASE011-S35); S31 Sunde and Dror (CASE011-S23). Comparison against public main commit `a2c9f419be750e35367a79981c98c150ab05295a` reconciled the 217 unique existing public URL records (201 generated manifest records and 16 existing static fallback rows). This handoff adds 35 new canonical URL records and seven case associations, for 252 projected unique public records. No earlier case, record, or legacy exception is removed.
- Only public citation metadata and public links are admitted. Consultation modes and pinpoint/usage limits are transcribed from Appendix B; this does not constitute independent full-text appraisal, human reviewer acceptance, empirical validation, or verification of continued access to every publisher. Source Hub registration is distinct from the private source-control checkpoint; its official private baseline was not supplied and its earlier validation disposition is not changed here. No private material or source text is redistributed.
