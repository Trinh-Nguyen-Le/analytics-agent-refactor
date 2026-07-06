# Validators

Standard-library Python validators for Power BI PBIR/TMDL artifacts. **No dependencies** — run with
any Python 3.9+.

## check_geometry.py
Validates PBIR page/visual JSON: schema URLs, geometry (position/size on canvas), and types.

```bash
python check_geometry.py <Report>/definition/pages
```
Exit code is non-zero when hard (ERR) issues are found.

## check_bindings.py
Resolves every field reference in the report against the semantic model's TMDL — catches measures /
columns that don't exist or were renamed.

```bash
python check_bindings.py <SemanticModel>/definition <Report>/definition/pages
```

## In CI
Both run in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) against any
domain that has a `05-semantic-model/` + `06-report/` pair. They no-op cleanly when a domain has no
report yet.

> Source: ported from the Eximbank reference project, where they gate every report edit via a
> PostToolUse hook.
