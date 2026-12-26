# Meltdown Deep-Dive Audit

Ten areas where critical bugs are most likely, grouped into four sessions.
The "leads" are starting points picked from a structural skim, not confirmed bugs.

## How to use

Start a fresh session and paste:

> Read AUDIT.md and run **Session N**. For each area: read the listed files fully, trace the
> real code paths, and hunt for critical bugs/flaws (crashes, data loss, security holes, races,
> hangs). Verify each finding by reproducing it or by tracing it end to end before fixing; skip
> style nits. Fix what is confirmed, following AGENTS.md. Then tick the area's checkbox and
> append the findings to the Findings Log at the bottom of AUDIT.md (file:line, what, fix, or
> "deferred" with why).

Rules for every session:

- Critical only: something a user would lose data, security, or the running app over.
- No large refactors. If a fix needs one, log it as deferred and ask.
- Run `scripts/check.sh` at the end (ruff, mypy, pyright, unit tests; repaired in Session 1).
  On this machine the tools live in the flake: `nix develop -c scripts/check.sh`.
- GUI behaviour can be driven headlessly (`tests/gui/`, Xvfb).

---

## Session 1 — What the model can reach (security)

Threat model: the model's output is untrusted (prompt injection via a web page, a file, a paste).

### [x] 1. Tool execution and the memory tool

Files: `meltdown/tools.py`, `meltdown/memory.py`, `meltdown/tooltools.py`

- `memory_path` (tools.py:305): path traversal, absolute paths, symlinks, `..`, odd unicode,
  very long names. Check every memory op goes through it (create/view/append/str_replace/delete).
- `tool_save_script` (tools.py:1096): the model writes a Python file into the scripts dir.
  Can it overwrite an existing script, choose the name, or get it run without the user asking?
- `tool_read_clipboard` / `tool_write_clipboard`: clipboard exfiltration into a later
  `read_url` call; is there any consent gate?
- `handle_tool_calls` (tools.py:697, ~370 lines): bound on tool-call rounds, malformed or
  non-dict arguments (`parse_tool_arguments`), unknown tool names, huge tool results fed back
  into context, exceptions escaping the worker thread.
- `get_enabled_tools` vs `execute_tool_call`: can a disabled tool still be executed if the
  model names it anyway?

### [x] 2. Outbound fetching (SSRF and resource limits)

Files: `meltdown/search.py`, `meltdown/models.py` (`save_image_url`, `read_file`, `long_url`)

- `check_public_url` (search.py:343) and `fetch_public_url` (search.py:364): is the check
  re-applied on every redirect hop? DNS rebinding (resolve-then-connect gap), IPv6, IPv4-mapped
  addresses, decimal/octal IPs, `localhost` aliases, non-http schemes (`file://`).
- Response size and time limits, decompression bombs, non-text content types.
- `save_image_url` (models.py:778): does it go through the same public-URL check? Size limit,
  file extension, destination path.
- `models.read_file` (models.py:928): what paths can end up here and who supplies them.
- The search scrapers (DuckDuckGo HTML, Google, 4get instance): crashes on changed markup.

### [x] 3. Clickable actions rendered from model output

Files: `meltdown/markdown.py`, `meltdown/output.py`, `meltdown/run.py`, `meltdown/commands.py`,
`meltdown/scripts.py` (`is_script`), `meltdown/args.py`

- `markdown_commandlink`, `markdown_scriptlink`, `markdown_filelink`, `markdown_promptlink`
  default to `"ai"` (args.py:175-178), so the model can emit links that run commands, scripts,
  or open files when clicked. Trace exactly what a click executes, whether the label can hide
  the real target, and whether a command link can reach `run_shell` / `run_python` (run.py:45-49).
- `Run.shell_cmd` and `run_async`: quoting, `shell=True`, what input reaches them.
- URL/file opening handlers: what is passed to the OS opener, and can it be a local executable
  or an option-looking string (`-something`).
- Any place where text from the model is passed to the command parser without a click.

---

## Session 2 — External control surfaces and secrets

### [x] 4. Scripts subsystem and the proxy IPC

Files: `meltdown/scripts.py`, `meltdown/exportable/meltdown_proxy.py`, `meltdown/scripts/*.py`

- `Scripts.run` (scripts.py:884, ~200 lines): how the subprocess talks back to the app, who else
  can connect to that channel (socket/pipe permissions, auth token), and what `_call` allows.
- Process lifecycle: `stop_script`, `stop_all`, app exit with scripts running, zombie processes,
  blocked reads, a script that never answers.
- `MeltdownAPI` methods invoked from the reader thread touching Tk directly
  (`get_input`, `choose`, `textbox`, `msgbox`, `print`): must be marshalled to the main thread.
- `tempfile` / `stash` / `log` path handling with script-supplied names and extensions.
- `get_script_path`, `scan_script_files`: name collisions, traversal in script names.

### [x] 5. Listener, signals, tasks, triggers

Files: `meltdown/listener.py`, `meltdown/signals.py`, `signals/server.py`, `meltdown/tasks.py`,
`meltdown/commands.py`, `meltdown/command_spec.py`, `meltdown/variables.py`

- Listener executes commands from a watched file. Review `is_trusted` (listener.py:25): file
  ownership and mode checks, symlinks, TOCTOU between the check and the read, default path in a
  shared temp dir.
- Signals: what `signals.json` can make the app send, where conversation content goes, URL and
  header handling, timeouts, blocking the UI thread.
- Tasks: timer rescheduling, overlap when a task outlives its interval, commands run while a
  stream is active, tasks firing during shutdown.
- Command parsing: alias and trigger recursion (alias calling itself), variable expansion
  loops, the command separator inside arguments, repeat counts without an upper bound.

### [x] 6. API keys, uploads, logs

Files: `meltdown/models.py` (key functions, 263-406 and 795-910), `meltdown/files.py`
(`write_private`), `meltdown/upload.py`, `meltdown/logs.py`, `meltdown/paths.py`

- Key files: permissions at creation (created 0600 or chmod after write?), `nofollow` usage,
  keys leaking into debug prints, error messages, logs, session files, or `print_config`.
- `get_custom_key` / `prompt_custom_key`: keys stored per `api_base`; can a key for one host
  be sent to another (prefix matching, trailing slash, redirect)?
- Upload: what exactly is sent, password handling, TLS verification, response parsing, the
  URL shown to the user, running on the UI thread.
- Logs: `safe_file_name` (logs.py:91) with tab names like `../x`, `.`, empty, very long,
  reserved characters; overwrite of existing logs; `make_pdf` inputs.

---

## Session 3 — Concurrency and lifecycle

### [x] 7. Streaming, threads, and stop/restart

Files: `meltdown/streaming.py`, `meltdown/models.py` (59-235, `release_lock`, `generate_image`),
`meltdown/job.py`

- Any Tk call made from a worker thread (display, output, dialogs, `app.root` access) instead
  of going through `after` / a queue. This is the most likely source of rare hard crashes.
- Lock discipline: every acquire has a release on all paths, including exceptions, early
  returns, and `stop_stream(restarting=True)`; `release_lock` when not held.
- Stop semantics: stop during model load, during a tool call, during title generation, during
  image generation; stop then immediate new prompt; `stop_all_streams` at exit.
- Per-tab state dicts keyed by `tab_id`: cleanup when the tab closes mid-stream, generator
  state in `get_generator_output` / `end_generator`.
- `process_stream` (streaming.py:656, ~370 lines) and `handle_tool_calls_completion`: partial
  chunks, empty deltas, tool-call fragments arriving out of order, the thinking filter
  (`filter_hidden_thinking`) with tags split across chunks.
- `do_generate_image` thread + `threading.Event`: timeouts and abandoned threads.

### [x] 8. Tabs, display, and widget lifetime

Files: `meltdown/display.py`, `meltdown/output.py`, `meltdown/close.py`, `meltdown/book.py`,
`meltdown/itemops.py`, `meltdown/delete.py`, `meltdown/autoscroll.py`, `meltdown/app.py`

- `after()` callbacks and bound events firing on destroyed widgets or closed tabs (27 `after`
  sites in app.py alone); callbacks not cancelled on close.
- Stale `tab_id` lookups returning `None` and being dereferenced; closing the tab that is
  streaming, the last tab, pinned tabs, `close_tabs` while iterating the tab list.
- Item operations (delete, edit, repeat, fork) keyed by index after the conversation changed
  or `Conversation.limit` trimmed items; off-by-one between display order and session order.
- Tk text index math in output.py (3000 lines): marks/tags after deletion, selection across
  snippet windows, very long lines.
- App shutdown order: saves, threads, scripts, listener, tasks.

---

## Session 4 — Data integrity and parsing

### [x] 9. Session, config, and file persistence

Files: `meltdown/session.py`, `meltdown/config.py`, `meltdown/files.py`,
`meltdown/datamanager.py`, `meltdown/paths.py`, `meltdown/args.py` (profiles, argfile)

- Which writes are atomic and which are not: `Files.save` / `write` vs `write_atomic`
  (files.py:44, 215, 219). A crash or full disk mid-write must not truncate the session.
- Debounced saves (`save` -> `do_save`): pending save lost on exit or on crash; save running
  while the conversation is mutated from a stream.
- `load_items` (session.py:372) and `Item.from_dict` with malformed, partial, old-format, or
  wrong-typed data; does `keep_broken` / `backup_broken` always run before overwriting?
- `Config.apply` / `valid_type` (config.py:250, 283): bool-vs-int confusion, None, lists,
  out-of-range numbers that later crash widgets.
- Two instances with the same profile writing the same files.
- `save_state` / `load_state` names used as file names (traversal, overwrite).

### [x] 10. Markdown, formats, snippets, tables

Files: `meltdown/markdown.py`, `meltdown/formats.py`, `meltdown/snippet.py`, `meltdown/table.py`,
`meltdown/find.py`, `meltdown/findmanager.py`

- Regexes that can backtrack catastrophically on adversarial or just long model output
  (nested `*`/`_`, unclosed backticks, long lines without spaces): this freezes the UI thread.
- Rendering during streaming: unclosed code fences, a fence closing mid-chunk, tables with
  ragged rows, zero columns, pipes inside code, huge tables.
- Index drift: replacements applied in sequence where earlier ones shift later offsets;
  processing inside code blocks or URLs that should be left alone.
- Custom link delimiters from args (`%@`, `$$`, `$^`, `@$`) reaching regexes unescaped; empty
  or identical delimiters.
- Snippet/table embedded widgets: copy/select returning different text than the source,
  leaks when the tab is cleared, find highlighting across them.

---

## Findings Log

Append one line per finding: `area N | file:line | what | fixed / deferred (why)`

### Session 1 (2026-12-26)

- area 1 | tools.py:636 `execute_tool_call`, :305 `memory_path`, :697 `handle_tool_calls` | traced, no critical bug: disabled tools are refused by name, memory paths are resolved and confined (symlinks, `..`, absolute paths), bad or non-dict arguments return an error string, rounds are capped by `max_tool_iterations` (20), exceptions stay inside the worker | no change
- area 1 | tools.py:1096 `tool_save_script` | the model can't pick the name or overwrite a script (random unused name), the tool is only offered by `/makescript`, and running it takes a click plus the Run menu item | no change
- area 1 | tools.py:1128 `tool_read_clipboard`, :361 `memory_view_file` | no consent gate: with the clipboard (or memory) tool and the search tool both on, an injected page can make the model read the clipboard and send it out in a `read_url` query string. All tools are off by default | deferred (needs a design decision: per-call confirmation, or blocking `read_url` after a clipboard/memory read in the same turn)
- area 1 | tools.py:361, :1128 | memory files and clipboard text are fed back to the model with no size cap; a huge one fails the request, it does not crash the app | deferred (not critical)
- area 2 | search.py:429 `fetch_public_url` | DNS rebinding: the host was checked, then resolved again by requests when connecting, so a name answering "public" first and `127.0.0.1` second reached local services and returned their content to the model. Reproduced against a local server | fixed: connections made for `read_url` verify the address they really reached before sending the request (`PublicAdapter`, search.py:21-78); reproduction now gets 0 hits
- area 2 | search.py:441 | the 15s timeout is per read, a server trickling bytes could hold the stream thread indefinitely | fixed: 60s total budget for the body
- area 2 | search.py `check_public_url` | scheme, redirect hops, IPv6, IPv4-mapped, decimal/hex IPs, `localhost.`, link-local metadata address all refused (tested). NAT64 `64:ff9b::/96` is allowed, only reachable on NAT64 networks | no change
- area 2 | models.py:778 `save_image_url`, :759 `read_reference_images`, :928 `read_file` | no public-URL check and no size limit, but the URLs come from the image provider's API response or from files the user attached, not from model text | deferred (not critical; could reuse `fetch_public_url`)
- area 2 | search.py scrapers | every scraper is wrapped, changed markup gives an empty result and falls through to the next engine | no change
- area 3 | output.py:2821 `run_link_command` | the confirmation for a disguised command link showed only `command[:300]`, so `/about` + 300 spaces + `& /program sh -c` displayed as a harmless command and, once accepted, ran the last AI response as a shell script. The same padding hid the tail of a link whose label equals its command, which ran with no question at all | fixed: the command is shown with whitespace collapsed, a padded command always asks, and one too long for the dialog opens in a scrollable box instead of being cut
- area 3 | markdown.py:577, :595 | `--markdown-promptlink` and `--markdown-scriptlink` were ignored, both link types were always parsed, so "none" did not stop the model from writing them | fixed: both now respect the setting (default "ai" unchanged; prompt/script links typed in a user message are no longer clickable unless set to "user" or "both")
- area 3 | app.py:575 `open_generic` | a link target starting with `-` was passed to the OS opener as an option | fixed: prefixed with `./`
- area 3 | output.py:2763 `promptlink_click` | a prompt link with a different label sends its hidden text as a prompt without asking. It grants nothing the model doesn't already have (only fragments are expanded), and scripts rely on labelled prompt links | no change
- area 3 | output.py:2821, command_spec.py:1558 | a command link whose label is exactly its command still runs on a single click, including `/program`, `/script`, `/upload*`, `/signal` | deferred (design decision: always confirm those commands when they come from a link)
- area 3 | run.py `run_shell` / `run_python` / `shell_cmd` | reachable only from snippet buttons (confirmation on by default) and user-configured lockets, argv lists everywhere, no `shell=True`; no model text reaches the command parser without a click | no change
- checks | scripts/check.sh, AGENTS.md | check.sh did `cd server` and AGENTS.md pointed at `utils/check2.sh`, neither exists | fixed: check.sh runs ruff, mypy, pyright and the unit tests from the repo root, AGENTS.md points at it

### Session 2 (2026-12-26)

- area 4 | scripts.py:884 `Scripts.run`, main.py:102 | nothing stopped scripts when the app closed. They run in their own process group, so one that was sleeping or waiting on a socket (not on the app) kept running after exit. Reproduced: the script was still alive five minutes after the app had gone | fixed: `scripts.stop_all()` runs when the main loop ends, whatever ended it
- area 4, 6 | models.py:343 `get_api_keys`, app.py:461 `get_env`, scripts.py:909 | the saved API keys are exported to `OPENAI_API_KEY` etc. for the model libraries, and every child process inherited them: scripts (including ones the model wrote with `/makescript`), the browser, the file opener, `/program` commands. Reproduced for both | fixed: `app.clean_key_env` puts those variables back to what the app was started with before anything is launched. A key the user exported in their own shell is still passed on
- area 4 | scripts.py:1034 reader loop | a line on the script's real stdout that was valid JSON but not a request (a child process printing `5`) got an error reply nobody was waiting for, so every later API call in that script returned the answer to the previous one | fixed: such lines are ignored
- area 4 | scripts.py reader loop and proxy | the channel is the child's own stdin/stdout pipes, nobody else can connect, no token needed. `getattr(api, name)` lets a script reach any attribute, but a script is the user's own code running as the user anyway | no change
- area 4 | scripts.py `MeltdownAPI.get_selected`, `set_clipboard`, `get_clipboard`, `log`, `upload`, `pick_file` | these call Tk from the reader thread. Ran clipboard, selection and log from a live script: tkinter hands the calls to the main loop and they work, no errors. Dialog-based calls (`get_input`, `choose`, `textbox`, `msgbox`, `print`) already go through `after` | no change
- area 4 | scripts.py:960 | the first run of a script with a `requirements.txt` builds its venv and runs pip on the main thread, the window is frozen until pip finishes | deferred (one-time and it does end; moving it means restructuring `Scripts.run`)
- area 4 | scripts.py `get_script_path`, app.py:1363 `save_temp_file` / `save_stash_file` | script names are matched against file names, no traversal. An extension like `../../x` only fails with "no such file". A script killed while its dialog is open leaves the reader thread waiting until the dialog is dismissed | no change
- area 5 | signals.py:120 `Signals.run` | the HTTP request ran on the main thread: the window froze for as long as the server took (4s server = 4s freeze, reproduced), and a server trickling its answer could hold it indefinitely since the 10s timeout is per read | fixed: the request runs in a thread and the result is printed in the tab it was sent from. Wrong types in `signals.json` now give "not configured properly" instead of an exception
- area 5 | listener.py:25 `is_trusted` | traced the shared temp dir cases: a file or symlink planted by another user fails the owner check, and the sticky bit stops them replacing ours, so there is no gap between the check and the read to exploit. Another user creating the default file first only stops the listener from working | no change
- area 5 | commands.py:72 `process_queues` | an alias that calls itself runs one step per 25ms tick forever; the window stays responsive and `/unsetalias` ends it. `/sleep nan` parks its own queue forever. No trigger mechanism exists in the code | no change (not critical)
- area 5 | commands.py:281 `try_to_run` | a mistyped command runs the most similar real one. Worth knowing next to the deferred command-link item from Session 1 | no change (by design)
- area 5 | tasks.py | task commands are queued on the main loop, a task that fires during shutdown just ends its own thread | no change
- area 6 | files.py:236 `write_private`, models.py `set_*_key` | a key file was created with the default mode by `touch`, the key written into it, and only then restricted to 0600. Checked: the file is now 0600 at the moment the content goes in | fixed: `fchmod` on the open file before writing
- area 6 | models.py:303 `get_custom_key`, streaming.py:1480 | the file name is built from the whole `api_base`, a different host can only collide by having `_` where the other has `/` or `:`, which is not a reachable host. `requests` drops the Authorization header on a redirect to another host. No key reaches a print, log or session file | no change
- area 6 | melt.py, upload.py | upload runs in a thread with a 60s timeout, TLS verification on, a bad response is caught. The server picks the URL that "Open" launches, and the server is the user's own `--melt-site` | no change
- area 6 | logs.py:91 `safe_file_name` | `../x`, `.`, `..`, empty and long names all end up as a plain file inside the logs dir. Existing logs are overwritten only when `--no-increment-logs` or an explicit name asks for it | no change
- area 6 | app.py:1363 `save_temp_file` | temp files in the shared temp dir are opened without `O_EXCL`; the name has the second and a random word in it, and Linux refuses to open another user's file there by default | no change (could add `O_EXCL`)
- checks | `nix develop -c scripts/check.sh` passes, `tests/gui/run.sh smoke` 30/30

### Session 3 (2026-12-26)

- area 7 | streaming.py:598 `do_stream` | stopping a stream threw away what it had written: the text stayed on screen but the item was saved with an empty answer, so it was gone after a restart or a refresh and was skipped in the history sent with the next prompt. Reproduced | fixed: a stopped stream saves its text and does nothing else (no duration line, no last-response update)
- area 8 | main.py:106, session.py:313 `flush`, config.py:349 `flush` | session and config saves are delayed 500ms and nothing wrote a waiting one when the window closed. Reproduced: a tab closed just before exit was back on the next start with its text, a changed setting was not saved | fixed: both are flushed when the main loop ends, whatever ended it
- area 7 | models.py:571 `do_generate_image` | the image worker thread drew in the tab and saved the session itself. tkinter passes the widget calls to the main loop, but the session save ran in the worker and could overlap a save on the main thread, both writing `session.json.tmp` (files.py:219) | fixed: the display and session steps run on the main loop; checked that every save now happens there and that stop and tab close during generation add nothing
- area 7 | streaming.py, models.py `use_model`, tools.py `handle_tool_calls` | every other widget call from the stream thread goes through `after`. All lock use is `with` blocks and none holds the lock across a Tk call, `release_lock` is unused. Per-tab state is cleared on finish, stop, restart and tab close (`stop_tab_work`), and a finished old thread can't clear the state of a newer stream (`finalize` compares the event) | no change
- area 7 | streaming.py:1584 `filter_hidden_thinking`, :1031 `parse_tool_calls` | tags split across chunks are held back and joined, an unclosed block is dropped at the end, empty deltas are skipped. Tool calls arriving without an index are merged into one and fail as bad arguments, which the model gets back as an error | no change
- area 7 | models.py:151 `get_generator_output` | restarting a generator stream leaves the old thread waiting on its queue until the app closes (daemon thread, nothing else waits for it) | no change (not critical)
- area 7 | streaming.py:243 `prepare_stream`, models.py:928 `read_file` | a URL attached as a file is downloaded on the main thread before the stream starts, the window is frozen for up to 10s per read | deferred (not critical; needs `prepare_stream` split so the download runs in the stream thread)
- area 7 | main.py exit path | quitting while a stream is running keeps the prompt but not the unfinished answer, the thread is cut off with the process | deferred (would need the exit to stop the streams and wait for their threads; ask first)
- area 8 | display.py:693 `clear`, delete.py:11 `delete_items` | clearing or deleting items while the tab is streaming does not stop the stream. Ran both: no error, a cleared conversation stays cleared and the running answer is not saved, deleting another item keeps the running one | no change (could stop the stream first)
- area 8 | close.py, book.py:617 `destroy_page`, output.py, autoscroll.py | closed a streaming tab, closed all tabs with four streams running, opened and closed tabs quickly: timers are cancelled or check that the widget still exists, late inserts find no tab and return, no callback errors | no change
- area 8 | output.py:2428 `get_number` | item numbers are counted from the markers on screen. They only drift from the saved order when an item with a hidden prompt follows one with no answer, which takes a script | no change (not critical)
- checks | `nix develop -c scripts/check.sh` passes, `tests/gui/run.sh` smoke 32/32 (two new checks), startup, fuzz and events pass

### Session 4 (2026-12-26)

- area 10 | markdown.py:676 `do_format` | every match on a line started its own search of the whole line, up to 999 widget searches each. A 10,000-character line repeating one token (`**a**a**a...`, what a model stuck in a loop writes) froze the window: not finished after 200 seconds, by the numbers it needed hours. Reproduced | fixed: a text that was already searched for on that line is skipped and each search moves past what it found; the same line now renders in about 5 seconds
- area 10 | table.py:29, :364 `fitting_rows`, :434 `trim_rows` | a table taller or wider than an X window can be (32767 pixels: about 1200 one-line rows at the default font, fewer with wrapped cells, or about 2000 columns) killed the whole app with an X error that Python can't catch. Reproduced with 1200, 1500, 2000 and 3000 rows and with 2000 columns | fixed: the grid is drawn up to 30000 pixels of height and 100 columns, a line under it says it is cut, and copy, TSV, JSON, pipe and sorting still work on all of the data. Rows streamed past the cut no longer rebuild the table (1500 rows streamed in 8 seconds)
- area 9 | session.py:440 `load_items` | a conversation whose `id` was not text loaded fine and then made every save fail ("Failed to save session"), so nothing done after that start was kept. Reproduced | fixed: such an id, a missing one, or one used twice in the file is replaced with a new one
- area 9 | session.py:440 `load_items`, :74 `Item.from_dict` | one wrong-typed field (`created: "abc"`, `items: null`, `name: null`) dropped the whole conversation with only a line on the terminal, and the next save wrote the file without it, no copy kept. Reproduced | fixed: loaded fields are brought to the type the app expects (`clean_str` and friends, session.py:29), so those conversations load. If something still can't be loaded, the file is copied to `session.json.broken` first
- area 9 | session.py:476 `load_items` | conversations past `--max-tabs` were not loaded, and the next save wrote the file without them: starting once with a lower limit deleted the rest of the session. Reproduced (4 saved, `--max-tabs 2`, 2 left in the file) | fixed: the ones that get no tab are kept as they were read and written back on every save, a message says how many. They open again when the limit allows
- area 9 | config.py:283 `valid_type` | a `models` list in `config.json` holding anything but text stopped the app from starting (traceback in `set_title`). Reproduced | fixed: such a list is ignored like any other value of the wrong type
- area 9 | config.py `apply` | started with font sizes of 0, -40 and 100000, negative `max_tokens`, `NaN` and `Infinity` temperature, a 20-digit `history`, an unknown theme, a 200,000-character system prompt: the app starts and saves in every case | no change
- area 9 | files.py:219 `write_atomic`, session.py, config.py, memory.py, commands.py, datamanager.py | session, config, memory, commands, autocomplete, data and the recent-item lists are all written to a temp file and renamed. The plain `files.write` is left for exports (logs, docs, named config states). Pending saves are flushed at exit (Session 3). A second instance of a profile is refused by the pid lock unless `--force` is given, then the last one to save wins | no change
- area 9 | session.py `save_state`, config.py `save_state` | the name goes into the path as typed, so `/savesession ../x` writes `x.json` outside the sessions directory. Always a `.json` file, and only from a command the user runs or a command link they click (see the deferred command-link item in Session 1) | deferred (not critical; could confine names to the directory, but `--session` and `--config` accept paths on purpose)
- area 9 | files.py:52 `load_list` | a recent-items list that can't be read is replaced at the next addition without a copy being kept. Input history and the like, not conversations | no change (not critical)
- area 10 | markdown.py `build_patterns` | timed every pattern against 60 kinds of 10,000-character lines and 13 multi-line texts (unclosed fences, nested lists, lone delimiters). Nothing backtracks badly: the worst are the four custom link patterns at 0.36 seconds for a line made only of their delimiter. Lines over 10,000 characters are skipped | no change
- area 10 | markdown.py, snippet.py | rendered the same samples in the live app. Slow but finite: a 10,000-character line of nothing but backticks or path separators takes about 10 seconds, 2000 code blocks in one answer take 35 seconds (17ms per snippet widget) | no change (not critical, linear)
- area 10 | table.py `update_content` | ragged rows, empty tables, a header alone, pipes inside code spans and escaped pipes, a table inside a code fence: all render, no errors. Sorting a cut table sorts all rows and shows the first ones | no change
- area 10 | args.py link delimiters | they are escaped before reaching the patterns (`utils.escape_regex`). Empty or identical delimiters were read, not run: an empty one would make most lines match that link type, which is the user's own setting | no change
- area 10 | output.py:1003 | snippet and table widgets are destroyed and their lists reset when a tab is cleared; find walks table cells through `table.cells`, which the cut keeps in step | no change
- checks | `nix develop -c scripts/check.sh` passes, `tests/gui/run.sh` smoke 41/41 (nine new checks: repeated-token line, huge table, odd session shapes, `--max-tabs`), startup, fuzz and events pass
