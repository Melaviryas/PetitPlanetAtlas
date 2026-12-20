# AGENTS.md

## Scope

- Keep PetitPlanetAtlas an offline atlas with the existing 139 fish, 96 insects, and 82 shore creatures. Treat species IDs as stable; additions or changes to articles, images, and categorization require a separate request.
- Maintain upstream attribution, unofficial-tool disclaimer, and GPL-3.0-only source licensing. Do not bundle user snapshots, accounts, or collection marks.
- v0.6.1-fix is the offline HTML line. The legacy Windows x64 app is independent. Do not restore GitHub Pages or its deployment workflow without explicit approval.

## Progress import

- Recognize the original snapshot, legacy string-ID arrays, and the versioned Atlas progress object by content. Do not infer uncollected status from missing IDs. Keep unknown status and unmatched IDs distinct. Default to merge.
- First-use migration can copy old browser marks when accessible. Persist an empty v0.6.0 record on confirmed clearing so it never silently restores old marks afterward. Clear only current-version marks.
- Export from the main page using current local marks, not an import preview. Keep the total first and the timestamp fixed per download.
- Test invalid and unknown input, default merge, cancellation, clear-confirmation, refresh persistence, and 317 catalog IDs.
- Build the offline file with `python offline/v0.6.1-fix/build.py` and update README/CHANGELOG when behavior changes. Do not publish real progress or start an online deployment.
