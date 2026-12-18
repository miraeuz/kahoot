# Mirae Arena V4.2 — release audit candidate

## Verified baseline
Commit 3365fd41751996f6942a0674da829937b2543025, workflow 50195476800, merged as 5e027a95cfe14ea430d956221164b47582496330.
- 46/46 Node tests; 13 Python scripts passed.
- 103 browser checks; 73 screenshots; 9 targeted axe scans reported no violations.
- Tested desktop/tablet/mobile; all three game modes, reconnection, score rules, editor drafts, report exports, avatar selection and management API.
- Reference comparison: original decorative artwork integrated; layouts closely follow references but are not pixel-identical. Differences include type, proportions, sticker edges and real statistics.

## RC2 changes
- Reject invalid JSON and non-object/invalid-action payloads with safe 400 errors.
- Do not expose unexpected exception messages to API clients.
- Prune expired login throttling entries.
- Fail closed rather than silently replace unreadable or malformed state; preserve original file.
- Add regression tests and update curriculum documentation. No game logic changes.

## Release gate
RC2 must pass full CI and production deployment before being called verified. No independent penetration test, cross-browser Safari/Firefox test or 100-player load test has been performed. Targeted axe scans are not a full accessibility certification. Render free instances do not guarantee persistent disk; custom avatar/history backups and durable storage are outstanding. Use strong host password, production environment, HTTPS, and classroom-appropriate access controls. Do not treat the restricted AST interpreter as a general Python sandbox.

### RC2 regression correction
The first RC2 workflow (50198381597) caught invalid topic selection returning HTTP 500. Expected question-selection errors now explicitly carry status 400, preserving safe actionable validation messages while unexpected exceptions remain generic 500 responses. Added targeted regression coverage.

## RC2 deployment and V4.2.1 follow-up
RC2 passed workflow 50199063411 (49 Node tests and Chromium audit), merged as 85ff36c5fea0aa75054a2ecb07778d2ddcf59006, and Render reported live. The prior isolated 100-student API test does not establish production capacity. V4.2.1 adds an authenticated, token-free data archive export. Automatic restoration, durable hosting, physical Safari devices and independent security review remain separate limitations.
