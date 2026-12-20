# AGENTS.md

## Scope

- Keep PetitPlanetAtlas an offline atlas with the existing 139 fish, 96 insects, and 82 shore creatures. Treat species IDs as stable; additions or changes to articles, images, and categorization require a separate request.
- Maintain upstream attribution, unofficial-tool disclaimer, and GPL-3.0-only source licensing. Do not bundle user snapshots, accounts, or collection marks.
- v0.6.2 is the offline HTML line. The legacy Windows x64 app is independent. Do not restore GitHub Pages or its deployment workflow without explicit approval.

## Progress import

- Recognize the original snapshot, legacy string-ID arrays, and the versioned Atlas progress object by content. Do not infer uncollected status from missing IDs. Keep unknown status and unmatched IDs distinct. Default to merge.
- First-use migration can copy old browser marks when accessible. Persist an empty v0.6.0 record on confirmed clearing so it never silently restores old marks afterward. Clear only current-version marks.
- Export from the main page using current local marks, not an import preview. Keep the total first and the timestamp fixed per download.
- Test invalid and unknown input, default merge, cancellation, clear-confirmation, refresh persistence, and 317 catalog IDs.
- Build the three offline files with `python offline/v0.6.2/build.py --assets <pinned-asset-directory>` and update README/CHANGELOG when behavior changes. Do not publish real progress or start an online deployment.

## Navigation and asset variants

- Biological overview, fish, insects, and shore form one group; no unrelated categories in multi-selection. Shared filters and collection view carry across categories. Catalog group and habitat filters remain scoped to the selected category set.
- Keep column presets and custom column selection in one setting. Keep file names ending 原图, 标准, 轻量 with identical version and IDs. Standard is lossless WebP, lightweight is WebP quality 88; original is unchanged PNG. All work offline.
- Build against the independently archived, SHA-256-verified source images and catalog.json. Do not commit extracted image files to the public source repository or put private credentials into CI. The initial v0.6.2 CI transport only recovers identical already-public PNG bytes; the local builder itself requires no old release.
- Always exercise 317 images, grouped navigation/filtering, three variants, import/export, clear/reload, and offline usage; never include private collection snapshots.
