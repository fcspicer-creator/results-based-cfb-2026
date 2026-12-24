# Results Only CFB Rankings

Results-only rankings for FBS and FCS college football, with separate Top 25 views and combined team evidence. Version 4.0 (balanced) includes the full 2026 season, through the January 2027 national championships.

## Views

- FBS Top 25: the FBS subset of the shared résumé-score calculation.
- Team evidence: all 266 Division I teams ranked together by combined score, with subdivision labels and every game's contribution.
- FCS: retains a separately labeled FCS-only comparison; these scores are not mixed into the combined ranking.

## Subdivision adjustment

The existing results-only calculation produces initial FCS strength values and internal FBS comparison strengths. A common log-odds shift is then fitted against completed FCS–FBS game outcomes, accounting for both participating teams' initial strengths. Two balanced smoothing games (one win, one loss) avoid infinite shifts when all cross-subdivision outcomes go one way. The fitted FCS strengths are fixed while all Division I teams' combined résumé scores are calculated using the existing win/loss, margin and venue rules. Neither subdivision receives a conference adjustment. The 2025 input is retained for archival compatibility but has zero influence. This is an in-sample modeling choice, not a validated prediction probability or a proof of ranking accuracy. Cross-subdivision venue imbalance is not separately fitted.

Every Division I win starts with 1 guaranteed point, plus six times opponent strength raised to 1.5 and the existing capped margin/venue bonuses. A loss costs 2 plus six times (1 − opponent strength) raised to 1.5, with the existing home-loss addition. The nonlinear exponent applies symmetrically to the two variable terms; it does not change the fixed win credit, fixed loss penalty, margin cap or venue terms. No flat FCS-win cap remains. Non-Division I wins earn exactly 0.05 total points with no margin/road bonus; non-Division I losses cost 8 plus the applicable home penalty. Every loss remains negative.

Define P as raw win points minus raw loss penalties; G as games played (including non-DI games); and A as the median game count across active Division I teams from both subdivisions. The net game score is 0.75P + 0.25(P/G)A, with zero adjustment for a team without games. Add the undefeated bonus afterward: 0.5 plus the strength of each defeated FBS opponent, only if the team has no losses. FCS and non-DI wins earn no undefeated bonus. Each score adjustment participates in iterative opponent-quality calculation, including the separate FCS comparison and the combined model. The conference network remains independent. Prior ranking-history columns retain the actual prior weekly report, which may have used an earlier model version.

The approved December 20, 2026 frozen-data test uses a 12-game reference schedule. It reproduces the preview's full 266-team rank/score results; it does not demonstrate predictive accuracy.

The separate FCS-only view retains its own calculation and game ledger, with the same FBS-opponent-only unbeaten-bonus rule. Its opponent strengths and scores can differ from the combined view, as explicitly labeled on the site.

## Data and operation

SportsDataverse provides FBS inputs. ESPN season-specific membership and individual team regular-season and postseason schedules supply FCS coverage. Reciprocal FCS games must agree, and shared FBS games must match existing final scores. Team IDs join sources. Canceled/postponed games are listed in fcs_coverage.json and excluded until final. These checks do not independently establish source completeness.

Use `python build.py --snapshot` to rebuild saved results offline, or `python build.py --refresh` for live results. Dependencies are in requirements.txt. Tests in the build reconcile records and points, validate dates and coverage, require convergence, and check shuffled-input stability. Six weight variations show FBS sensitivity ranges.

The update schedule is Sundays at 17:00 UTC (10 a.m. Mountain Standard Time), with the final update January 31, 2027, after the January 25 CFP championship. Army–Navy, bowls, and FBS/FCS playoffs are included. The 2026 season window falls entirely in Mountain Standard Time after this November 8 change. Team and conference rankings recalculate on each refresh. No paid API keys are required. A failed build preserves the prior live site.

Downloads include combined_rankings.csv, full_rankings.csv (FBS), fcs_rankings.csv (FCS-only), game_evidence.csv (combined), fcs_game_evidence.csv (FCS-only), full report JSON, inputs, coverage metadata and calculation source. INITIAL_EVIDENCE.md is an archived pre-FCS-treatment report, not the current methodology.

## Earned conference network

Only current-season, completed interconference Division I games determine conference strength. Each game is counted once. Conference nodes span FBS and FCS; independents are individual team nodes. Non-DI games and within-conference games are excluded. No margins, venue, team résumé averages, rank bonuses, historical seeds, or external ratings enter this solve.

A Colley-style linear system uses C = 2I + schedule Laplacian and b = 1 + (wins - losses)/2, then solves C r = b simultaneously. The published score is 100r. The equal neutral regularizer is not earned credit or conference reputation: it supplies two units of neutral weight to keep sparse/unbeaten samples finite. An unplayed node is 50. Equal network scores share a rank. Weakly linked or disconnected schedules limit cross-group comparability.

Team opponent strengths now derive only from team results; conference membership and the archived 2025 baseline cannot affect a team's score. Conference network strength is display-only and never fed into team calculations. Average member résumé is descriptive only. Previous-ranking columns preserve the actual previous weekly report, which may use the earlier methodology.

Method reference: [Colley's original matrix-method explanation](https://www.colleyrankings.com/matrate.pdf). This implementation applies the joint solve to conference nodes and individual independents rather than using an external team ranking.


## Playoff field projections (2026 rules)
`playoffs.py` runs on every snapshot and weekly refresh, after rankings are calculated. It never alters team scores. FBS selection uses four major-conference projected champions, the highest-ranked other-six-conference team, Notre Dame's top-12 provision, and remaining at-large teams. FCS uses its separate ranking, 11 projected champions and 13 at-large teams. The highest-ranked eligible team is the champion proxy; these are not official standings or clinched bids.

FCS excludes four reclassifying programs and Florida A&M, plus projected MEAC/SWAC postseason commitments. Unseeded placement is illustrative, avoids prohibited conference rematches and does not model travel geography. Before selection, later-round slots remain blank. After selection, official committee brackets replace projections and actual winners advance as described below. The pages link current official rules. Review eligibility and rules before reusing for another season.

## Official playoff brackets (2026–27)

`official_playoffs.py` reads the public NCAA FCS and CFP bracket pages, decoding their public bracket data without executing scripts. A complete field with the expected unique teams/seeds and advancement paths switches that subdivision from projections to official mode after Selection Day. Empty templates never count as selected fields. The FCS field is confirmed; FBS waits for December 6.

Committee seeds and actual bracket paths never enter SPICER METRIC calculations. Only final, non-tied scores advance a team; an in-progress lead does not. The saved `official_playoffs.json` retains the last confirmed bracket on feed failure and the page displays a warning with its original update time. Official fields cannot silently revert to projections. Finished titles display the national champion.

`python build.py --brackets-only` refreshes brackets while retaining the saved rankings date and results. Normal Sunday ranking refreshes also check brackets. Additional GitHub runs are at 15:00 UTC (8 a.m. Mountain) on November 29; December 6, 12, 13, 19, 20, 31; and January 2, 12, 15, 16, 26—the mornings after the published 2026–27 playoff dates. December 6 at 23:00 UTC checks after the CFP selection show. There are no hourly checks. If a game is rescheduled beyond these dates, the next Sunday run still checks it; revise the date list when an official schedule changes. GitHub and source delays can delay updates.

Tests: `python -m unittest test_official_playoffs -v`. Fixtures are public NCAA bracket data: the 2026 FCS selections, the unannounced 2026 FBS template, and completed 2025 brackets to verify both full advancement paths and champions. Retrieved November 24, 2026.
