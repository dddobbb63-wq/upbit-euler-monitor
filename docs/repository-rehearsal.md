# Real repository rehearsal (read-only)

The PR-only workflow clones the public repository to a temporary CI mirror. It verifies a Git bundle restore and replays two actual historical production publications (Surge and Euler, Dec 12 2026), comparing all seven report files on both local destination branches to the original committed bytes. No GitHub refs are pushed, no secrets are required, no backup bundle is uploaded. Only the JSON validation result is retained.

This is a historical publication rehearsal, not live market validation or independent backup. The CI runner is ephemeral and shares GitHub's failure domain. Actual external encrypted retention, SQLite archive retention and restore, production parallel cycles, scoped credentials and owner branch policy remain deployment gates. Do not enforce PR-only main before coordinated reader cutover.
