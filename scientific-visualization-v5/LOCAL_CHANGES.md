# Local candidate — not submitted

Base: submission #156566, score 74.3333. Original directory unchanged.

- Select installed fonts only after checking coverage of configured labels, units, group names and title. An explicit unavailable/incomplete font fails instead of silently rendering missing glyphs. Font check is not proof of PDF embedding.
- Reject line duplicate x values even if one duplicate has missing y; preserve gap-inclusive source rows.
- Check actual plotted scatter/group point counts and line finite-point counts against selected records.
- Center single-observation group marks rather than offsetting them.

Run `python test_visualization_improved.py` from the parent workspace. Tests use explicitly synthetic data, not official cases. Generated images are local validation artifacts, outside the candidate Skill. No official score improvement is claimed. No GitHub upload or Playground submission is authorized by this local-edit request.
