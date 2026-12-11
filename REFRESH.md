# Refresh without Chrome

1. Fetch `refresh-request.json` on `main` using the GitHub plugin.
2. Update `requested_at` to the current UTC timestamp, using the fetched blob SHA.
3. Save with a commit message beginning exactly `Refresh rankings:`.
4. Check the push workflow for the returned commit SHA until deployment succeeds.
5. Verify the report timestamp in `latest.json` and the published site.

The commit prefix selects `python build.py --refresh`, including current game results, ranking validation, official playoff brackets, bowl schedules, and publication. Request-file contents are an audit record and are never executed. Ordinary pushes still rebuild the saved snapshot. Scheduled updates and the season window are unchanged. No ranking formula changes are required.
