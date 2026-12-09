---
name: fable-review
description: Use when the user asks for a Fable review of writing, code, or another artifact (including “Fable로 리뷰해줘”). Show the review in a pane in the caller’s Herdr tab by default.
---

Follow the installed herdr-spawn skill for the review brief, approvals and completion. Use the launcher below for a visible review from any working directory, including a Codex daemon serving a Herdr terminal.

1. Prepare a scoped review prompt with the artifact, audience and requested criteria. Follow the user's sharing and editing constraints. Reuse a live reviewer only when it belongs to the current task and parent. Otherwise choose a distinct Herdr name.
2. Run this skill's `scripts/review.sh <name> <absolute-prompt-file>`. Keep the project working directory. This uses herdr-spawn's ordinary launch in the caller's tab. Pass `--tab` before the name only if the user explicitly requests a separate tab. With missing inherited placement the launcher resolves an exact, unique resumed Codex thread. If no unique parent is found, report the blocker; do not send the request to a hidden CLI.
3. In the Herdr app, verify in `herdr-app ls` that both terminals occupy distinct panes in the same tab for an ordinary launch. Use the printed terminal with `hc read` to verify receipt, then `hc wait` and `hc read` to collect the review. In the Herdr TUI use its agent wait/read commands. User-owned startup dialogs stay in the review pane.
4. Report the actual feedback. Apply it to the artifact when requested.
