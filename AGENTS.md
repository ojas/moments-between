# Agent instructions

Read README.md, DESIGN.md and the relevant user guide under docs/ before changing the pipeline. Use NYI to mark proposed, unavailable features. Keep the tool local-first, minimal, reproducible and useful from a terminal. Preserve existing user edits. Prefer small, coherent changes and update example config and tests alongside behavior changes.

- Never commit raw footage, music, generated outputs, private metadata, credentials or local absolute paths. Repository is public. Do not change visibility or license without owner direction.
- Do not alter originals. Keep editorial decisions separate from rendering backends.
- Maintain explicit units: configuration seconds, edit plan integer timeline frames, media timestamps as probed. Account for rotation and source availability. Document fallback behavior and limitations.
- Keep seeded selection deterministic. Do not silently relax constraints. Validate failure paths.
- Run `python -m unittest discover -s tests -v` and report what was actually tested. Distinguish synthetic tests from real Resolve import verification.
- Keep documentation concise, actionable and aligned with implementation. No invented capabilities or unnecessary dependencies.
