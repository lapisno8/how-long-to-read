# How Long Must a Shot Stay?

A small self-check for storyboard dwell time: instead of guessing a
`min_dwell_s` per shot, list what the viewer must newly read in that shot
(`read_elements`: new location, same location, new person, seat relation, gaze shift,
prop state, hand change, dialogue line (actual duration when timed),
reaction, enter/exit, text reading), sum a
per-element starting estimate, and flag any shot that stays shorter than
its information load — including a declared `min_dwell_s` set below the
estimate.

The per-element seconds are hypotheses to calibrate with real viewers
(watch at normal speed, then retell the shot's `read_goal`), not textbook
values. Passing this check means dwell and information load balance on
paper; it does not prove the audience read the shot.

Run: `python3 dwell_check.py storyboard-dwell.json` (exit 0 pass,
1 problems found, 2 bad input). The counterexample file exits 1 with
5 findings. The example also passes the companion cut-continuity checker
from the previous day's card.
