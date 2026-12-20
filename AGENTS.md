# AGENTS.md

## Scope

- Keep PetitPlanetAtlas an offline atlas with the existing 139 fish, 96 insects, and 82 shore creatures. Treat species IDs as stable; additions or changes to articles, images, and categorization require a separate request.
- Maintain upstream attribution, unofficial-tool disclaimer, and GPL-3.0-only source licensing. Do not bundle user snapshots, accounts, or collection marks.
- v0.6.0 is the offline HTML line. The legacy Windows x64 app is independent. Do not restore GitHub Pages or its deployment workflow without explicit approval.

## Progress import

- Accept the original Heybox snapshot and a bare JSON array of numeric string IDs shared with MaaPetit. Map to catalog IDs, skip unknowns, deduplicate, and default to merge. Never use a shared list to infer that omitted items should be removed.
- First-use migration can copy old browser marks when accessible. Persist an empty v0.6.0 record on confirmed clearing so it never silently restores old marks afterward. Clear only current-version marks.
- Test invalid and unknown input, default merge, cancellation, clear-confirmation, refresh persistence, and 317 catalog IDs.
- Build the offline file with `python offline/v0.6.0/build.py` and update README/CHANGELOG when behavior changes. Do not publish real progress or start an online deployment.
