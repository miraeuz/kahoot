# Mirae Arena — Python asoslari

A standalone classroom multiplayer game inspired by live quiz games and competitive programming platforms. Uzbek student and host UI. No external SaaS, npm installation or cloud account required to run locally.

## Start on Windows or Linux

Requirements: Node.js 22 and Python 3.10+ (`python3` on Linux/macOS, `python` on Windows). The bundled MIT-licensed React 16.0.0 / ReactDOM 16.0.1 browser distributions let the project run without downloading npm dependencies. The UI uses class components. See `public/vendor/LICENSE.txt`.

- Windows: double-click `START-WINDOWS.bat`, or open PowerShell in this folder, run `$env:PYTHON='python'; npm start`.
- Linux/macOS: `npm start`.
- Host: `http://localhost:5173/#host`, login **admin**, password **12345678** (local classroom default).
- On the host computer use `ipconfig` (Windows) or `hostname -I` (Linux) to find its LAN address. Students visit `http://HOST-LAN-IP:5173` on the same network. Allow TCP port 5173 through the host firewall for the private classroom network only. Enter their names and the PIN shown by the host. Do not run separate servers on each student's computer.

## Game flow

1. Host creates one live room with a six-digit PIN. Up to 100 registered participants (load capacity not verified). Duplicate names are blocked; host can remove a participant before starting.
2. Host chooses Kahoot 2 (32 randomized questions, exactly 2 per topic and 8 of each format; optional 64 randomized questions) or starts the coding contest directly. The four formats are multi-select, true/false, typed console output, missing code. The host controls progression; answers lock after submission or time expiry. When everyone answers or time expires, scores and correct answers are revealed. Leaderboard updates on the shared server. Host can close a question early.
3. Correct answers get up to 1000 points (multi-select: 500 per correct choice, both must be selected, no wrong choices). Standard score uses `round(max * (1 - elapsed / duration / 2))`, with full points under 0.5 seconds. The optional Mirae accuracy setting gives full points for correct answers regardless of speed. No score bonus for streaks. These are inspired by documented classic Kahoot mechanics: https://support.kahoot.com/hc/en-us/articles/115002303908-How-points-work . This is not an official Kahoot product or a complete reproduction of every game mode.
4. After the quiz, each participant may spin exactly once for a server-randomized 0%, 10%, 20% or 30% bonus on earned quiz points, each equally probable. No paid rewards. Host can proceed to the contest or finish the quiz-only game. Wait until everyone has spun before proceeding if fairness is important.
5. Contest: 20 tasks, configurable 10–120 minutes (default 60). Select any task, write code, run the visible example, then submit against all server-held cases. Each accepted task earns its points once. Later attempts cannot remove or duplicate points. Combined ranking = quiz + bonus + contest points. Host can finish early; time expiry also finalizes the contest.
6. Final podium and downloadable JSON teacher report, containing answers, per-player points and submitted code. During the contest the host sees recent submissions and can export a report. Use projector fullscreen in the host header. No Telegram integration in this release; host downloads reports locally.

## Curriculum

Current release scope: **sections 2–13**, 12 sections, 130 topics, 4,224 quiz variants and 343 Python coding problems. Section 14 is intentionally excluded. The original Academy course starts at section 2. The bundled `bank.json` is the authoritative release bank; older generation scripts and historical release notes describe earlier subsets, not the complete current curriculum. Advanced topics are assessed with controlled exercises rather than an unrestricted Python runtime.

## Technical architecture and security

- React frontend, Node HTTP API, server authoritative PIN/phase/timers/answers/scores, 700 ms polling (not WebSockets), server JSON persistence via atomic replacement; a single server instance and a single active room. LocalStorage stores session token, answer drafts, code drafts and theme. Reconnecting with the same browser restores the same player. A student who clears storage midgame needs host assistance; late join is deliberately disabled.
- `judge.py` evaluates only explicitly permitted AST constructs, not arbitrary submitted Python with `exec` or `eval`. Supports basic assignments, print/input, arithmetic, conversion, selected math functions, string indexing/slicing/methods and f-strings. No loops, custom functions, arbitrary imports, files, networks or attributes. It is a deliberately limited beginner interpreter, not a full CPython sandbox. It checks output, not every suggested technique (the comment exercise explicitly checks for a comment). Child process wall timeout, concurrency cap, size limits, and Unix resource limits are included. Public deployment of arbitrary code evaluators requires independent security review.
- Bank answers and hidden cases stay outside `public/`. Host password is server-only. `12345678` is intentionally weak per classroom request; do NOT expose that default on the public internet. Set `HOST_PASSWORD` to a strong secret before internet deployment; `NODE_ENV=production` refuses to start with the default. Run behind HTTPS with private networking or authentication and rate limiting. `state.json` contains learner data and session tokens; keep it private and back up or delete as appropriate. A new room replaces the previous state, so export before starting another room.
- No guarantee against collusion, shared devices or cheating outside the application. Host and students must use distinct browsers/profiles if testing on one machine. One active room, no multi-server database, no public hosting verified.

## GitHub Actions / deployment

`.github/workflows/ci.yml` runs JS syntax/build checks, the multiplayer integration test, and the Python reference/security checks on push and pull requests. It uploads a runnable server artifact. It does **not** deploy a stateful server to GitHub Pages. GitHub Pages cannot run Node/Python or persist live game state.

To create the repository yourself with the GitHub CLI (if authenticated and authorized):

```sh
git init -b main
git add .
git commit -m "Mirae Arena initial release"
gh repo create mirae-arena --private --source=. --remote=origin --push
```

Or create an empty private repository on GitHub, then add its remote and push. Do not commit `state.json` or `.env`.

A Dockerfile is supplied for a long-running host (not a serverless static site). Set a strong `HOST_PASSWORD`, mount a persistent state volume, and use HTTPS at the reverse proxy:

```sh
docker build -t mirae-arena .
docker run --rm -p 5173:5173 -v mirae-state:/data -e HOST_PASSWORD='CHANGE_TO_A_STRONG_SECRET' mirae-arena
```

## Verification

`npm run build`, `npm test`, `python tests/test_judge.py`. Integration checks use two simulated clients through the real HTTP API, with a complete 32-question game, bonus spin, contest submit, idempotent scoring, and report access. Python checks all 20 reference solutions (58 cases), rejection of unsupported/dangerous expressions and output matching. Isolated Chromium test used the actual React/JS/CSS with an API bridge to a live local server and in-memory browser storage due to normal navigation being blocked; checked UI flow, remount recovery, code submission and podium. Normal browser navigation, physical LAN devices, load testing, Windows execution, public deployment and remote CI have not been verified. The CI workflow is included but not remotely run.

## V2 — compact and responsive UI

The React screens keep the original quiz, wheel, contest, storage and API flows. V2 adjusts rem-based sizes, responsive layouts, light/dark colors, and adds a decorative CSS perspective word field flowing left to right. The header animation toggle is remembered locally; reduced-motion preferences disable it. No additional runtime packages are required.

The host has a unified room toolbar with PIN copying, report export and **Musobaqani yakunlash**. Ending from a live question scores the submitted answers exactly once before finalizing. Ending from the lobby, reveal, wheel or contest preserves earned points and opens the final podium. Only a host may end a competition; confirmation is required in the UI. Export the report before opening a new room or redeploying on a free ephemeral filesystem.


## Phase 1 — expanded curriculum catalog

The first taught unit remains source section 2 (Python asoslari, topics 2.1–2.16). All 64 original question IDs and 20 original contest problems are preserved. Each topic has 36 quiz items (9 of each format), total 576 items, 512 new. New content is authored from the lesson examples and terminology. Related variants share family IDs so a session cannot repeat the same scenario. Questions carry difficulty and source metadata. Optional sectionId and topicIds are accepted by the server for future host settings. Existing UI still offers 32 or 64 questions across the full section, randomly sampling the expanded bank. Subsets use 2 or 4 per topic. Future units may be appended with globally stable numeric topic IDs and source section IDs. Dashboard, settings UI and automatic progression are later phases.


## Phase 2 — Host Studio

Host login opens a dashboard with overview, question library, game creation, and history. Select a section or individual topics, search and save up to 20 named question sets in the current browser. New games use 2 or 4 random questions per selected topic and retain the existing accuracy/speed scoring toggle and independent 20-problem coding contest. An active room cannot be replaced, even by a host request with confirm=true. Hosts can return to an active room without stopping the game. Completed rooms retain up to 30 summary records in server state; full detailed reports are available for the current room only and should be downloaded before creating another game. Free Render storage is ephemeral. The catalog/history endpoint is host-only and contains no answer bank or judge tests. Automatic next, advanced settings, and additional curriculum units are later phases.

## Phase 3 — game rules

Host Studio has four presets, 2/4/8/12/16 questions per topic, question format and difficulty filters, question duration override, optional synchronized countdown, manual/automatic progression and reveal delay. The server rejects insufficient distinct question families instead of silently repeating questions. Legacy clients retain the original selection algorithm. Rules are fixed at room creation. Classic and accuracy modes retain the original points; double mode doubles speed-based points, practice has zero quiz points while retaining correctness. Optional streak bonus: +100 for third, +200 fourth, +300 thereafter. The wheel supports classic, gentle, boost and disabled presets; if disabled, the host can choose a manual transition, direct contest or final. Practice mode does not disable independent contest points. Auto-next guards stale question IDs and stores deadlines in room state. Countdowns hide question contents until the server opens them. Saved sets include new rules. The original quiz bank and contest judge are unchanged.

## Phase 4 — Arena visual system

The visual layer is refined without changing server.mjs, question selection, the question bank, or the judge. New original inline SVG icons, mode illustrations, favicon, safe React text-based Python syntax highlighting, score meters, compact dashboard metrics, answer feedback, timer, podium and decorative celebration are included. No external image or animation dependencies are required. Existing motion preferences and OS reduced-motion settings disable decorative animations. All original navigation and actions are retained. Browser visual/accessibility verification is the Phase 6 gate; the new render smoke tests exercise React element structure, not a browser layout.

## Phase 5 — interaction and recovery

Saved sessions now display a restoration screen rather than a transient join form. Requests have a 15-second timeout; connection failures retain drafts, show reconnect controls, and warn that a timed-out mutation may already have succeeded. No automatic mutation retries are performed. Destructive actions use an in-app accessible confirmation with initial cancel focus, Tab containment, Escape dismissal and focus restoration; native inert disables the background on modern browsers. Host password visibility can be toggled. Student quiz keyboard shortcuts are 1–4 for options and Ctrl/Cmd+Enter to submit; typing fields do not intercept digits. Shift+Tab leaves the code editor. Reveal progress uses the configured reveal interval. The server, scoring, questions and judge are unchanged. Full browser and mobile verification remains Phase 6.

## Phase 6 — interaction audit

Corrects cleared draft persistence, submitted answer display, stale network responses, offline mutation guards, input limits, scoped numeric shortcuts and keyboard exit from the code editor. Esc then Tab leaves the editor; normal Tab inserts four spaces. Scoring and judge rules are unchanged.

## V3 release candidate

Consolidates phases 1–6. The first browser CI attempt could not install Chromium because the floating ubuntu-latest image changed to Ubuntu 26.04. The release workflow now pins Ubuntu 24.04 and Playwright 1.58.0 (after the browser download certificate-verification fix). The browser fixture uses a 90-second question duration so layout screenshots and simulated reconnects do not consume an ordinary student timer. This does not change production defaults. Deployment requires passing CI; the Render free filesystem remains ephemeral. Export reports before changing deployments. The repository currently contains the source answer bank; do not rely on source secrecy for high-stakes exams.

Release audit run 12 successfully installed Chromium and passed welcome, dashboard and library checks at 360, 390, 768 and 1440 px. It stopped on an exact accessible-name lookup in game settings. Explicit accessible names were added to the settings select controls; the full browser lifecycle remains a required release check.

### V3 browser follow-up

The compatible runner completed Chromium installation and passed welcome, dashboard, library, and settings overflow checks at 360/390/768/1440px, plus essential accessible-name/ARIA checks on those screens. The first lifecycle audit stopped at an exact-text participant selector because avatar initials and the name shared one element. Names are now separate, initials are decorative, and the audit checks server membership as well as the displayed name. Failure screenshots/text are retained for subsequent debugging. The release gate remains mandatory.

## V4 curriculum increment

Section 3 Operatorlar adds 320 questions, 20 problems; preserves all section 2 records. Explicit topic selection can span sections. Legacy clients default to section 2. Coding problem sections are validated and frozen at room creation. Judge supports bounded bit operations and ternary expressions, not arbitrary code execution. New reference-answer and section authorization tests are required.

## V4 Studio RC1

Unfold-inspired React interface, not a Django migration. Collapsible remembered sidebar, breadcrumb, section cards, recent real game summaries, appearance settings, neutral light/dark palette and full-width responsive workspace. Quiz topics and coding sections may be selected independently; problem section selections are saved with sets. Legacy rooms and clients preserve section 2 defaults. Existing SVG icon system is retained and used in new navigation. Production remains V3 until browser verification.

## V4 RC2 — Boshqaruv oqimi

Adds the eight Academy section 4 topics, 256 generated quiz variants and 24 original coding tasks, bringing totals to 1,152 questions and 64 coding problems. Existing sections stay unchanged. Restricted AST interpreter now supports if/elif/else, pass, literal/OR/wildcard match, for/while, loop else, break/continue, and bounded range/enumerate/zip/sorted/list/tuple. Iterables max 1,000 items, 12,000 interpretation steps, existing CPU/memory/process limits remain. No arbitrary execution, functions or imports beyond existing math allowlist. CI checks reference solutions, fixture outputs, loop bounds and selection. Generated variants are not equivalent to 256 independently authored conceptual questions.

## V4 RC3 — Funksiyalar

Adds 11 topics from Academy section 5, 352 generated quiz variants and 33 coding tasks (99 cases), total 1,504 questions and 97 problems. Judge supports bounded user functions, positional and keyword/default arguments, *args/**kwargs, lexical frames, global/nonlocal, lambda, recursion (32 active function calls), lazy yield generators and single-clause generator expressions, and user-function decorators. The subset is intentionally not full Python; annotations, arbitrary imports, classes, yield from, send, and arbitrary execution are unsupported. Existing execution limits remain. Each new reference solution and quiz fixture is checked in CI. Existing UI and curriculum retained.

## V4 RC4 — Maʼlumotlar tuzilmalari

Adds all 14 Academy section 6 topics, 448 generated quiz variants and 42 coding tasks (126 cases), totaling 1,952 questions, 139 coding tasks and 59 topics. Collection support uses explicit AST handlers and allowlisted native collection operations: list/tuple/set/dict, indexing, comprehensions, Counter/defaultdict, typed array, deque, map/filter, sorted(key), unpacking. Only named safe imports from collections and array are available; no general imports or arbitrary execution. Existing budgets and process limits remain. All question outputs and problem reference solutions require CI verification. Some full Python semantics are intentionally unsupported. Previous dashboard and curriculum preserved.

## V4 RC5 — Istisnolar (xatolar)

Direct curriculum source: https://github.com/miraeuz/python_academy/blob/ae73a9b25382e9ebd8e4737df4cc6ec111ab3fc1/academy/src/data/course.json (section 7), and the 7.1–7.2 runtime and 7.3–7.7 exception workbook files at that revision. New Arena variants and stdin/stdout coding tasks are adapted from lesson explanations and workbook exercise patterns, not a verbatim import. Adds 224 questions, 21 problems (63 cases), totals 2,176 questions, 160 problems, 66 topics. The judge supports typed try/except/else/finally, simple exception classes, raise/assert, exception args and names, and read-only in-memory StringIO context exercises. Real filesystem access, arbitrary imports, general classes and arbitrary code execution remain disabled. Interpreter policy failures are not catchable as student exceptions. CI must validate all prior and new solutions before release.

## V4 RC6 — OOP

Academy course and object_workbooks, advanced_objects, model_modules at ae73a9b25382e9ebd8e4737df4cc6ec111ab3fc1. All 13 topics covered by 416 adapted quiz variants; 30 coding problems (90 cases) cover 8.1–8.9 and 8.13. Topics 8.10 (native subclassing), 8.11 (dataclass), 8.12 (Enum) are quiz-only in this release. Restricted judge adds interpreted classes, instances, methods, selected special methods, single/multiple inheritance with C3, super, class/static methods, abstract methods, property getter/setter, nested class declarations and limited slots. No native arbitrary class execution, private internals, general class decorators, native subclassing, dataclass or Enum support. CI checks full CPython outputs for trusted quiz fixtures and judge compatibility where supported. Existing curriculum preserved.

## V4 RC7 — Modullar va paketlar

Source: Academy course.json, model_modules/9.1–9.2 and package_labs/9.3–9.6 at ae73a9b25382e9ebd8e4737df4cc6ec111ab3fc1. Adds 192 quiz variants and 18 coding tasks (54 cases). Package and relative-import quiz snippets use a documented synthetic package in trusted CI fixtures only. Coding tasks for package layout, relative imports and module search are data-model exercises, not multi-file projects. Judge supports math aliases, named allowlisted math imports, public interpreted-object getattr/hasattr/callable/dir, and a fixed script __name__. No real sys.path, arbitrary module loading, private introspection or filesystem access. Existing releases retained. Full verification required.


## V4 RC8 — Standart kutubxona

Section 10 adds 20 lessons, 640 quiz variants and 60 coding problems with 180 cases. Coding tasks model library operations with bounded existing interpreter primitives; they do not enable filesystem, subprocess, networking or unsafe deserialization. Only the existing restricted math imports are available. Total: 105 topics, 3,424 questions, 268 problems. Release requires CI verification.


## V4 RC9 — PyPI va virtual muhitlar

Six Academy lessons (11.1–11.6), 192 quiz variants, 18 coding tasks and 54 test cases. The coding tasks operate on supplied fixtures and strings, not real package installation, publishing, environment access or introspection. Total: 111 topics, 3,616 quiz questions, 286 problems. CI verification required before release.

## V4 RC10 — Mashhur paketlar (amaliy)

All ten Academy lessons (12.1–12.10): 320 quiz variants, 30 coding tasks, 90 test cases. Total: 121 topics, 3,936 questions and 316 problems across 11 sections. HTTP, business search, secrets, SMS, scraping, browser automation, PDF, Excel, CQS and NumPy tasks use supplied data or pure Python models. No real external API calls, environment access, file manipulation, browser automation or third-party imports are enabled in the student judge. Existing curriculum preserved; CI verification required.

## V4 RC11 — Django bilan veb-ilovalar

All nine Academy lessons (13.1–13.9): 288 quiz variants, 27 coding tasks, 81 test cases. Total: 130 topics, 4,224 questions, 343 coding problems, 12 sections. MVT, views, migrations, admin, ORM, templates, routing, REST API and deployment are assessed using controlled data and Python models, not live Django applications. No actual database, framework imports, environment access, shell commands, filesystem or network access are enabled. Previous curriculum preserved. Release requires successful CI.

## V4.1 — Universe Edition

Curriculum release scope is now complete at sections 2–13: 12 sections, 130 topics, 4,224 quiz variants and 343 coding problems. Section 14 is intentionally excluded. Universe adds optional server-validated character avatars from the two supplied chibi sheets (35 superhero and 16 anime tiles, two local WebP atlases), a modal join flow, distinct host login, refreshed light/dark UI, dashboard quick actions and expanded CSS 3D word lanes. Avatar IDs travel with room state and reports; old clients and persisted players retain initials fallback. No external image URLs or student photo uploads. The word field uses CSS perspective rather than a new Three.js dependency. Artwork supplied by project owner; public use remains subject to underlying rights. Existing judge, quiz bank, room rules and authentication preserved. Release requires CI.

## V4.1 RC2 — Expanded Universe

202 selectable avatars across ten collections. Existing IDs preserved; server validates every group and index. All new artwork was supplied by the project owner. Confirm rights before public/commercial distribution. Host Studio shows real current-room and curriculum counts, searchable read-only avatar library, and current-room avatar usage; no invented analytics or new multi-room architecture. The landing wordmark is lowercase mirae, rendered using locally served Three.js 0.170.0, with a static fallback, motion preference and visibility-aware cleanup. Run npm install once to provision the Three.js assets; the server continues to work with the static fallback if the optional assets have not been provisioned. Docker provisions them during build. No changes to scoring, quiz or judge.

## V4.2 RC1 — Team Arena

Host-led classroom game inspired by Baamboozle: 2–8 teams, 8/16/24/32 numbered tiles, selected curriculum sections, answer reveal, manual correct/incorrect adjudication, optional power tiles, revision-checked server state, resume and tied winners. Team play is projected from the host computer, not a second student PIN room. Existing multiplayer rooms and judge remain separate. The same existing state file stores the team game; persistence across infrastructure resets depends on the hosting volume. No answer-bank access for guest or student tokens.

## V4.2 — Reference design phase 1 (landing)

Rebuilds the landing page around the published Universe reference: lowercase mirae arena headline, separate rotating Three.js wordmark, orbital decorations, real character assets, primary join/admin actions, feature strip, avatar showcase and functional in-page navigation. Uses original CSS artwork, not a flattened screenshot; Uzbek UI and six-digit PIN semantics remain. Student registration and Host Studio reference redesign are subsequent phases.

## Reference design phase 2 — Student registration

Large right-side desktop registration overlay with the original landing visible alongside it; stacked mobile dialog, progress indicator, two-column student name and room PIN, searchable ten-collection avatar chooser, and explicit back/submit actions. Existing six-digit PIN and optional avatar rules are unchanged. Native form validation, focus trap, inert background, Escape and remembered avatar selection are retained. No account is created before joining a room.

## Reference design phase 3 — Admin login and original artwork

Adds locally served, optimized WebP galaxy art (1439×810, 109,554 bytes) to the landing, registration header and Host Studio entry. The new admin dialog uses an illustrated control-center panel, existing server authentication, password visibility, accessible focus management, invalid-login feedback, responsive layouts and the existing light/dark setting. No third-party image CDN or external authentication is required. Existing character avatars and all game modes are preserved. The visual reference remains the target; this phase does not yet redesign the full dashboard.

## Phase 04 — Reference Host Studio dashboard
Real metrics, saved history activity graph (30 stored rooms maximum), curriculum availability, live room controls, search and avatar gallery. No synthetic analytics. Avatar upload and collection editing remain future work.

## Phase 05 — Avatar management
202 immutable bundled avatars, up to 12 additional collections and 40 custom avatars. Host-only upload, rename and deletion; raster normalized to 96 × 96 PNG; public catalog contains metadata only. State-file storage may reset on Render free instances.

## Phase 06 — Team Arena Universe
Team identities use the existing public avatar catalog and are validated by the server; old rooms remain compatible. Projector fullscreen uses the browser API with an in-page viewport fallback. Updated scoring feedback, hidden tiles, power-up cards, progress and tied winner podium. Quiz/classic rules and answer reveal boundaries are unchanged.

## Phase 07 — Quiz & Coding Universe
Cosmic lobby/countdown/podium, accessible quiz progress, collapsible ranking, clearer answer cards, responsive coding workspace, reversible editor expansion, confirmed draft clear, and explicit score breakdown. Existing game engine, timer, bonus distribution, judge and saved drafts are unchanged.

## Reference fidelity pass (before final audit)
Edge-connected matte removal on local bundled sprites, with cached canvas output and original sprite fallback. Dark-mode cosmic surfaces, larger foreground characters, full-height desktop registration with 10-column all-avatar grid, more compact Host Studio and functional avatar-management shortcuts. No synthetic data or game-rule changes.

Reference artwork: the approved reference designs supply two decorative-only crops (hero character ensemble and dashboard mascot). The UI is still built from real components and all forms, cards and data remain live. Existing sprites are the fallback if artwork cannot load.

## V4.2 RC2 — Final release audit candidate

Reference corrections are merged. The prior verified UI artifact contains 73 screenshots, 103 passed browser checks, nine targeted accessibility scans without reported violations, 46 passed Node tests and 13 passed Python test scripts. RC2 adds malformed-request validation, generic unexpected-error responses, expired login-attempt cleanup and fail-closed handling of damaged state files. This is a release candidate pending its own full CI and deployment. Render free storage is ephemeral; back up reports externally and do not rely on custom uploads or history surviving redeploys. Public deployment requires a strong HOST_PASSWORD and NODE_ENV=production. The restricted Python judge is not a general-purpose sandbox. See RELEASE-AUDIT.md for evidence and remaining acceptance criteria.

## V4.2.1 reliability candidate
The History page adds a host-only downloadable JSON archive of up to 30 completed quiz/contest summaries and custom avatar collections and PNG data. The archive excludes credentials, session tokens, room PINs and active game state. Store it securely because summaries may contain student names. This is an export, not automatic restore or durable hosting. Team-game history is not included. No hosting plan change.

Firefox and WebKit Linux smoke tests supplement the existing Chromium audit. They cover responsive landing and registration, host authentication, team game, student reconnect, quiz answer, theme switch and archive download. WebKit is not certification on physical Safari/iOS devices.

## Reference specification refinement
Registration matches the reference's icon-first category strip, larger ordered avatar presentation, neon panel, larger hero typography and CTAs, and four-feature strip. Host Studio matches the five luminous metric cards, larger icons, compact sidebar, three analytics cards and avatar collection tabs. All data, language, game rules and real six-digit PIN remain unchanged. Exact pixel equality is not claimed; browser screenshots remain the acceptance evidence.

Original decorative orbit wordmarks extracted from the uploaded reference artwork are used for the dashboard and the static landing fallback. Real Three.js remains available with motion enabled. No form, buttons, stats or interface screenshot was used as a background.
