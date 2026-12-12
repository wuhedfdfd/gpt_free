---
name: traceable-science-figures
description: Analyze scientific tables and SQLite data and produce publication-ready figures with executable provenance, explicit cleaning rules, captions and element-level verification.
---

# Traceable science figures

Start with CASE_WORKFLOW.md. The objective is completion of the whole actual task, not just generation of a figure. Build the requested-action coverage table, use case_check.py to inventory the contract and sql_extract.py for reproducible read-only SQLite extraction when needed. Do not assume that the current case asks only for plotting because the Skill title mentions visualization.

For materials, botanical and chemical classification datasets read SCIENTIFIC_CASES.md before analysis. It addresses the supplied topic's specific risks: source variants, category codes, zero-valued composition, unequal time spacing, incompatible scales, cross-format verification and requested inferential/multivariate work. Never replace those tasks with the five generic plot types.

Use actual case materials to deliver results, not recommendations alone. The case's requirements override defaults below. Work in /app/work and write final artifacts to /app/output. Locate this skill's helpers relative to this file, never assume the installation directory is writable.

## Establish the contract before analysis

Read /input/case.json, task.md and environment/resources.yaml wherever provided. Inventory actual input files and read the entire output_contract. Preserve every required output field and case_id in result.json; do not replace the original schema with a generic one. Record missing materials as missing, rather than synthesizing data. Save a partial result.json early, then update after execution. Inspect data dictionaries, units, grouping keys, missing sentinels, source version and intended comparison before selecting columns. Labels such as Concrete/Iris/Wine are not evidence of file contents, row counts or units. Do not replace supplied snapshots with sklearn copies or internet datasets.

For SQLite, open read-only, enumerate sqlite_master and PRAGMA table_info, examine keys and row counts; save executed SQL and parameters. Check join cardinality and unmatched keys before trusting aggregates. Distinguish NULL, zero, empty strings and query failure. Never modify source databases.

## Execute a reproducible analysis

Write a case-specific run.py, run it, and retain it with the outputs. Use installed Python scientific libraries; inspect versions and available formats first. Copy/hash source inputs; retain row identifiers and original values. For each conversion, exclusion or imputation record rule, affected row ids, original/new values and reason in changes.csv. Do not automatically discard duplicates (they may be repeated measurements), remove outliers, coerce all text columns or impute. Report missingness and parsing failures per field. Use per-analysis complete cases only when justified, reporting both total and effective n. Preserve the cleaned table and exact plotted table separately.

Compute requested summaries from data, with units and denominators. For independent observations use sample SD (ddof=1); SE=SD/sqrt(n). A mean's t interval uses t quantiles and independent experimental units. Repeated observations need subject-aware aggregation or intervals. Do not mistake technical replicates for sample size. With n<2 report dispersion/interval unavailable. Report method and assumptions for any tests; adjust a defined multiple-testing family when applicable. Do not add significance stars without computed tests. Correlation is not causation. Distinguish categorical class codes from continuous quantities; never average class labels. Do not pool features with incompatible units into one mean. Use fixed random seeds for jitter, resampling and sampling and retain all analysis data.

## Choose and implement visual encodings

Follow task requirements first. Otherwise choose distribution -> histogram/ECDF or raw points plus boxplot; group comparison -> points/distributions plus explicitly defined interval; association -> scatter; ordered time -> sorted line with missing gaps; matrix -> heatmap with explicit colorbar limits. Explain the selected type and at least one rejected alternative in methods.md. Do not use pies for arbitrary comparisons, connect unordered classes, interpolate missing observations silently or draw bars with truncated baselines. Scatter axes can be restricted if disclosed. Log axes require positive values and labeled transformation; retain/report zero or negative exclusions. Avoid dual axes; use aligned panels for incompatible units. Heatmap correlation bounds should be -1 to 1, and missing cells distinguishable from zero. For many categories prefer facets or horizontal layout; disclose any top-k selection and retain the remainder in tables.

Assign stable group colors AND marker/line patterns so meaning survives grayscale. Use a colorblind-friendly palette (e.g. #0072B2, #D55E00, #009E73, #CC79A7, #E69F00); never use color alone for classes. Label axes with actual units (unknown units explicitly unknown), legend entries with source group values and each panel with a letter. A caption must state source, variables, n and unit of replication, transformations, exclusions, interval type, methods and what marks represent. A scale bar is needed only for spatial imagery with actual calibration; do not invent one for tabular charts.

## Export and verify actual artifacts

Default to 85 mm single-column or 180 mm multi-panel width, >=7 pt final text, >=0.6 pt lines; prefer fewer legible panels over miniature charts. Use matplotlib PDF fonttype=42 and SVG fonttype=none when available, export PDF/SVG plus >=300 dpi PNG (600 for line art if requested). Respect explicit journal dimensions. Detect fonts with font_manager; choose installed glyph-supporting fonts and check warnings. Do not claim embedded fonts without checking. If Chinese glyphs unavailable use faithful English labels with bilingual mapping, disclose it. Include editable code and underlying data.

Inspect rendered PNG at final size using available image tools, checking overlap, clipping, missing glyphs, legend identity, grayscale distinguishability, meaningful tick formatting and panel order. Repair visible defects and re-export. Verify bitmap pixel dimensions/DPI and vector output existence. Never report visual inspection when no image was opened.

For each plotted series save an entry in figure_manifest.json: figure/panel, source file hash, row ids or reproducible selection predicate, x/y field and unit, aggregation, n, interval formula, transformation, axis scale/range, group-to-color/marker mapping, plotted CSV path and caption path. Each displayed aggregate must be recomputable from the cleaned data. Independently recompute selected values (e.g. SQL versus pandas, or group reductions versus explicit arrays), assert count conservation and check intervals enclose their estimate. Save checks with observed/expected/tolerance and pass/fail, not merely a claim of correctness. Run scripts/audit.py on final output for portable file integrity evidence; this helper is not a scientific correctness validator.

## Finish against the original contract

result.json must retain the original required fields and case_id, with actual results/paths in their specified types. Add honest status, sources with file/table/row/column locators, uncertainty and change records if compatible. Distinguish not_applicable, missing, failed and partial. A figure needing manual repair is partial. Save methods.md, captions, cleaned/plot tables, code, logs, dependency versions and manifest. Validate JSON without NaN/Infinity, confirm every referenced path exists, rerun run.py and compare numeric results and stable plot data. Do not claim deterministic PDF byte hashes (timestamps may change). Summarize real limitations. Do not invent official scores or baseline comparisons; platform supplies those.

## Executable plotting path (version 2)

For ordinary CSV data use scripts/plot_table.py INPUT CONFIG FRESH_OUTPUT_DIRECTORY after reading the dictionary. This implements group/raw points with SD or SE, scatter, shared-bin histogram, numeric-x lines with missing gaps, and complete-case Pearson correlation. Read TOOL.md for configuration. Choose the kind from the question, never generate all five mechanically. Adapt case-specific run.py for SQLite extraction, temporal dates, long/wide reshaping, units, paired data, hypothesis tests, confidence intervals, multi-panels and requested analyses. The helper does not perform these. It preserves source.csv and config plus a portable script and exact reproduction command. Source rows, effective n, numeric means, histogram counts and export dimensions are checked; review quality.json and actual PNG. Helper outputs supplement, not replace, original-contract result.json and task-specific scientific results.

See USAGE.md for a minimal illustrative call and scope; TOOL.md for executable configuration.
