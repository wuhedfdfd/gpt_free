# Case completion, not merely plot generation

At start read the entire case, original task, dictionary and tool inventory. Use:
`python SKILL_DIR/scripts/case_check.py /input/case.json --report /app/work/case_inventory.json`
The original output_contract may be natural language, a field map or JSON schema: inspect its actual representation. This tool never guesses its format or produces formal answers. Write a requirements.json with fields [{"name":"case_id","type":"string"}, ...] and files ["result.json", ...] derived from actual task. Dotted names address nested object keys, not array indices. Do not invent required fields or omit official ones. If a formal schema validator is provided, also run it; this helper is not a substitute.

Build a task coverage table before analysis: each requested question/action -> source -> code/query -> numeric/table/figure evidence -> final contract field -> pass/partial. Prioritize all required questions before optional figure variants. For scientific cases with multiple steps, one good plot alone is insufficient. Preserve exact requested SQL results and cleaning/analysis rules even if they are not plotted. Reconcile all final narrative numbers with tables.

## SQLite

Read actual schema, inspect values and determine keys/units. Write SELECT queries with explicit aliases and parameter bindings. Example (illustrative only): `SELECT species, COUNT(*) AS n FROM measurements GROUP BY species ORDER BY species`. Run:

`python SKILL_DIR/scripts/sql_extract.py DATA.sqlite query.sql /app/work/extracted --parameters parameters.json`

parameters.json is optional, a JSON object matching named placeholders. Tool is standard-library only, opens mode=ro/query_only, emits query.csv, query.sql and query_evidence.json with schema, source hash, null counts and row count. It refuses duplicate headers, BLOBs and overwrites. It does not decide if joins or aggregation are scientifically valid. Before joins execute COUNT and COUNT(DISTINCT key), then after join count multiplicity and unmatched keys. Save checks, not just the final SELECT. CSV NULL becomes empty: preserve null evidence or use explicit status columns in SQL if empty strings also occur.

## Final check

`python SKILL_DIR/scripts/case_check.py /input/case.json --result /app/output/result.json --root /app/output --requirements /app/work/requirements.json --report /app/output/contract_checks.json`

Check original required types manually as well. Do not mark completed just because this limited checker passes. In the coverage table verify all requested analyses have actual evidence. Paths in result.json must refer to final files, not /app/work temporary files. Copy executed case-specific run.py and SQL into /app/output. Write dependency versions, commands and honest uncertainties. When a requested inferential analysis cannot be justified, report the limitation rather than hiding it behind a descriptive graph.

The code inside this Skill is for execution, not just reading: choose a helper when suitable, run it and inspect results. For code adaptation preserve source IDs, configuration, numeric checks and source hashes. Do not waste the 900-second case budget generating every possible plot. First save a valid partial response, then complete requested tables/analyses, then required figures and captions, then QA, then improve aesthetics if time remains.
