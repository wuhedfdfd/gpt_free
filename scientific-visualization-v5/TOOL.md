# Executable plotting tool v2

Local candidate update: automatic installed-font glyph coverage checks include actual labels, units, groups and title; font_check.json records selection. If no font can represent them, supply a suitable installed font or explicitly translated labels. No silent fallback. Trend duplicate-x checks now include rows with missing y; manifest includes source rows for missing gaps. Object-level point counts are recorded in quality.json. These checks do not replace visual inspection or official-case validation.

Dependencies: Python >=3.10, pandas >=1.5, numpy >=1.23, matplotlib >=3.6, Pillow >=9. Inspect actual environment versions; install only if runtime permits. No scipy needed. Source: original code in this submission. Run:

`python /skills/weekly-skill/scripts/plot_table.py INPUT.csv CONFIG.json /app/output/figure1`

Output directory must be fresh. CONFIG example (illustrative, not an official answer):

```json
{"kind":"group","y":"response","group":"condition","units":{"response":"mg/L"},"interval":"sd","replication_unit":"independent sample","title":"Response by condition","width_mm":120,"height_mm":90,"dpi":300}
```

Input illustrative CSV: condition,response with rows A,1; A,3; B,2; B,4. Expected mean A=2, B=3, sample SD=sqrt(2), n=2 each. Colored points show observations, black points show means, bars show explicitly selected SD. Repeated observations violate independent-replicate interpretation and require case-specific adaptation.

kind: group/scatter/histogram/line/correlation. x and y name explicit numeric columns for scatter/line; y for group/histogram; columns lists numeric fields for correlation. Optional group is a categorical column (max 6 categories, stable lexicographic order). Optional labels maps columns to display names, units maps numeric fields to units; unknown units are labelled honestly. missing maps each numeric column to exact sentinel strings (default blank only). No inferred sentinels, imputation, automatic outlier removal or hidden numeric transformations. Numeric conversion failures are recorded; analysis uses complete cases across specified fields. Censoring syntax requires case-specific parsing. interval supports sd/se/none, not confidence intervals. histogram bins defaults 10, shared across groups. font defaults DejaVu Sans; choose an installed suitable font for non-Latin labels and inspect rendering. width_mm/height_mm/dpi are explicit, minimum 300 dpi. The tool uses linear axes; log plots need explicit adapted code and nonpositive handling.

Artifacts: original source.csv, raw.csv with stable CSV-record row IDs, cleaned.csv, plot_data.csv, issues.json, statistics.json (group statistics or bin counts), correlation.csv when applicable, caption.md, figure_manifest.json (hash/fields/units/group mapping/row IDs/axes/dimensions/versions), quality.json, figure.png/pdf/svg, config, script and reproduce.txt. CSV row IDs refer to logical records plus header, not physical lines in multiline CSV. No final case result.json is generated automatically. No claim that default fonts cover every glyph or that visual review is automated.

Line plots sort numeric x and preserve missing y as gaps, reject duplicate x within complete groups; dates and irregular missing time points need adapted logic. Correlation uses common complete rows, not pairwise varying n. Constant columns yield undefined gray/NA cells. No causal interpretation. The helper is intentionally narrow: requested SQL, regression, tests, corrected p-values, CIs and additional panels must be executed in case-specific code.
