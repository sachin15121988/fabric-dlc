# Source patterns (L2)

For each source type: the usual Fabric ingestion route, the change-detection method, the known traps, and what to ask the customer. Verify connector support and limits in Microsoft Learn before you commit to a route (`VERIFY` marks the items to check).

Route names are a starting point. The Solution Architect picks the route in phase 2 and records it as an ADR.

## Quick map

| Source type | Usual route | Change detection | Main risk |
|---|---|---|---|
| SQL Server (on-prem) | Copy activity via on-prem gateway, or Mirroring where supported | Watermark or CDC | Gateway capacity, long-running queries on OLTP |
| Azure SQL / SQL MI | Copy, or Mirroring | CDC, watermark, change tracking | Throttling on the source, DTU or vCore impact |
| Oracle | Copy via gateway | Watermark (indexed column) or log-based via third party | Licensing, timestamp precision, time zone |
| PostgreSQL / MySQL | Copy via gateway, or Mirroring where supported | Watermark or logical replication | Replication slot growth (Postgres), binlog settings (MySQL) |
| SAP ECC / S/4HANA tables | Copy with SAP connector, or SAP ODP / CDS extraction | ODP delta, or timestamp | Extractor licence and approval, delta queue management, large initial loads |
| REST API | Copy (REST) or pipeline with Web activity plus notebook | Watermark param, or cursor and pagination | Rate limits, pagination, schema changes without notice, auth token expiry |
| SOAP | Notebook or custom code | Watermark param | Slow and fragile, WSDL drift |
| SFTP / FTP | Copy from SFTP, or a file-drop landing area | File name and modified date | Late or partial files, file naming changes, duplicate files |
| Blob / ADLS Gen2 / S3 | Shortcut (no copy) where allowed, else Copy | File modified time or event trigger | Small file counts, shortcut vs copy cost |
| CSV / Excel from business users | Landing area plus notebook; Dataflow Gen2 only for small volumes | File name pattern | Manual changes, header drift, Excel formats, encoding |
| Event Hub / Kafka | Eventstream to Eventhouse or Lakehouse | Event time and sequence | Ordering, duplicates, retention decisions |
| Cosmos DB | Mirroring where supported, else Copy or Change feed | Change feed | RU cost on the source, partition keys |
| Dataverse / Dynamics | Dataverse link to Fabric (`VERIFY`) or Copy | Watermark on modifiedon | API limits, relationship complexity |
| Salesforce | Copy (Salesforce connector) | Watermark on LastModifiedDate | API call limits, bulk API for large loads, deletes need a separate job |
| Another Fabric item | Shortcut or direct query | Not applicable | Access control across workspaces |
| Existing data warehouse on-prem or other cloud | Copy, or Mirroring where supported | Watermark or CDC | Network path, egress cost |

## Per-source checklist

Before the design is approved, each source needs answers to these questions. If the answer is not known, it goes to `open_questions`.

1. **Access.** Which account or identity? Who approves it? Is it licensed for this use (SAP extractors, API terms)?
2. **Network.** Public, gateway, VNet or private link? Who owns the firewall rule?
3. **Keys.** What is the business key? Is it stable? Can it be reused after delete?
4. **Change.** Which column or mechanism shows change? Is it indexed? Is it set on every write, or only some?
5. **Deletes.** Does the source flag, drop or archive deleted rows?
6. **Time.** What time zone is the change column in? Is it server or client time? Any late-arriving data?
7. **Volume.** Rows and bytes per day, initial load size, peak window.
8. **Limits.** API rate limits, concurrency, file size, extraction windows that the source owner imposes.
9. **Schema.** How often does it change? Who is told? Are there versioned schemas?
10. **PII and classification.** Which columns? Are they needed downstream? Is there a masking requirement?
11. **Recovery.** How far back can the source replay? Can a day be re-extracted?
12. **Ownership.** Named contact for outages and schema changes.

## Default ingestion template (metadata row)

Use this shape for the control table. The generic pipeline reads it.

| Column | Example | Purpose |
|---|---|---|
| source_id | sap_orders | Ties to the YAML |
| object_name | VBAP | Source object |
| load_type | incremental | full, incremental, cdc, file |
| watermark_column | UPDATED_AT | Incremental key |
| last_watermark | 2027-01-15T02:00:00 | Stored after commit |
| target_table | bronze.sap_vbap | Landing table |
| schedule | 0 */4 * * * | Cron in project time zone |
| dq_rules | vbap_not_null_keys | Rule set for silver |
| is_active | true | Switch off without deleting |
| owner | data-platform | For alerts |

## Pattern: incremental watermark load (generic)

1. Read the control row. Get last watermark.
2. Query source where watermark > last watermark and watermark <= now minus safety lag (for late data, for example 15 minutes).
3. Write to bronze as append with metadata columns.
4. Record row count and the new maximum watermark in the run log.
5. Update the control row only after the write succeeds.
6. On retry, the same window is re-read. Silver MERGE makes that safe.

## Pattern: file drop

1. Watch the landing folder for the file pattern.
2. Check the file has not already been loaded (name plus size or checksum, stored in control table).
3. Validate header and schema against the stored schema. Drift raises a P3 alert and stops the load for that file only.
4. Load to bronze with `_file_name`. Move to processed. On failure, move to quarantine and raise a P2 alert.

## Pattern: CDC or mirroring

1. Confirm the source has CDC enabled and retention long enough for the outage window you need to cover.
2. Use the native CDC or mirroring feed into a Fabric item. Keep operation type (insert, update, delete) in bronze.
3. Silver applies changes with MERGE, using the operation column to handle deletes.
4. Monitor replication lag and source log growth. Lag above the freshness SLA raises a P1 alert in production.

## Pattern: REST API with pagination

1. Keep the endpoint, page size and auth in the control table, with the secret reference in Key Vault.
2. Page through results. Save each page to a landing area before parsing.
3. Handle 429 and 5xx with backoff. Record the rate limit headers in the run log.
4. Parse and load to bronze. Store the raw response for the first run of a new endpoint, to help debugging.

## Pattern: streaming

1. Define the event schema and its versioning rule.
2. Eventstream routes events to Eventhouse for near-real-time analysis, or to a Lakehouse table for the medallion path. Choose one per use case and record it.
3. Deduplicate using the event ID and the event time. Plan for late events.
4. Set retention on the Eventhouse table according to the use case, and record it.

## Known traps

- Timestamps without time zone. Confirm the zone with the source owner, and store UTC in silver.
- Watermark columns that are updated by batch jobs at the end of the day, which makes incremental loads miss rows. Use a safety lag and reconcile counts.
- Auto-increment keys that reset after restore.
- Soft deletes handled as hard deletes, or the reverse.
- Source extracts that include a header row or footer count line.
- Excel files that change the type of a column between days.
- Cross-source customer keys that differ in format (leading zeros, case, trailing spaces). Standardise in silver and record the rule.
