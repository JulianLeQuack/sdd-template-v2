# SDD v2
An owner-accepted release.json on main defines scope. One immutable slice per issue
and PR. No production changes before failing tests. Codex implements, Claude reviews
independently, only the owner merges. Changes to scope, automation or these rules
require explicit human review. CI and the current Claude verdict are mandatory
for product merges. No direct pushes to main, deployment, force pushes or bypasses.
