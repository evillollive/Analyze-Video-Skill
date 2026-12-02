# Changelog

All notable changes to `/analyze-video` are documented here.

## [Unreleased]

### Added
- **Icon.** A reel of amber frames around a play button, a nod to View-Master reels. `.claude-plugin/icon.png` (1024 px) is the plugin icon that Claude Code and plugin directories show, `docs/assets/icon.svg` is the source, and the README shows it in its header.

## [1.14.1] - 2026-12-01

Install instructions for the Claude app, Claude Code and other agents, with a one-command Claude Code install from this repository's plugin marketplace. The license now names Alex Perrault as the copyright holder.

### Changed
- **Install instructions by app.** The README's install section now has a route for the Claude app (upload the `.skill` file), Claude Code (install from this repository's plugin marketplace in one command, or two on older versions, and update with `/plugin marketplace update`), and Codex or other agents. A test checks that the README's install lines match the marketplace and plugin names, so a rename can't break them silently.

### Fixed
- **Copyright holder.** `LICENSE` now names Alex Perrault instead of the GitHub account name, matching Mapper Keeper.

## [1.14.0] - 2026-11-14

Best-quality copies now take YouTube's higher-bitrate Premium streams, check free space first and keep the user's cookies file safe. The skill can remember its usual answers, make captions for local video files, and build the analysis-lens documents again, with fuller pages.

### Added
- **YouTube Premium streams in best copy.** YouTube makes a higher-bitrate "Premium" encode of many videos. It is often offered over HLS to anyone, with no account, and a Premium account's cookies add HTTPS versions. yt-dlp's sort ranks HTTPS above HLS and then by bitrate, so best copy took a regular H.264 stream instead: on a real 40-minute video, 1.55 Mbps H.264 instead of 1.83 Mbps Premium VP9, with no cookies needed. Best copy now uses a Premium stream whenever one exists at the best resolution and frame rate, preferring HTTPS over HLS, then VP9 over AV1, then bitrate, and prints which one it chose. A Premium stream at a lower resolution never replaces a higher-resolution one. The result JSON has `premium_stream`.
- **Free-space check before a best-copy download.** The download is estimated and the temp folder must have about twice that free (separate streams plus the merged file). Before, a small disk filled part way through with "No space left on device".
- **Playback note.** After a best-copy download, the script prints and returns `playback_note`: the file holds the original streams, so it needs no re-encode to keep or play, and it names the players that open it (VLC, IINA, Plex, Infuse; not QuickTime for MKV, VP9, AV1 or Opus).
- **Lens guidance from a real run.** `references/lenses.md` now says where the limits paragraph goes, how to count shots and the share of cutaways, that lenses need more frames than the usual suggestion, how to open a content summary, and how to time and count brand moments in a reference review.
- **Saved defaults.** `scripts/defaults.py` remembers the user's usual answers (frames per video by length, one or separate documents, save folder, the delivery options, and for downloads the container, captions and folder) in `~/.config/analyze-video/defaults.json`. When answers are saved, the skill reads them back and asks once whether to use them, instead of asking up to nine questions. With none saved, it asks as before and offers once to save the answers. The kind of analysis, focus ranges, cookies and low-quality copies are still asked every time.
- **Captions for local video files.** `captions.py --source <file>` now works on a local video: subtitle files next to it (`clip.srt`, `clip.en.vtt`) are converted to SRT, VTT or a timestamped text transcript, and a video with none is transcribed with Whisper when a Groq or OpenAI key is set (`--no-whisper` turns that off; it uploads the audio). Before, captions mode rejected local files. `--list` shows the subtitle files found.
- **Docs: exporting a cookies file** when yt-dlp can't read the browser (VMs, containers, macOS keychain), and **running in shells that cut commands off** or kill background jobs, and **small sandbox disks**.

### Fixed
- **Two-up documents left pages half empty.** A section's text was kept with its frame table so they would start on the same page, but Word and LibreOffice keep a paragraph with the whole table, so any section that didn't fit jumped to the next page. The text is now kept with the first row of frames only, and the space around two-up frames is tighter. On a 3-minute filmmaker breakdown the document went from 7 pages to 6, with no half-empty pages.
- **The spec check blocked lens documents.** The analysis lenses call for sections with no frames (an overview or summary, "How it was built", "What to borrow", "Key points", "Assessment"), but `lint_spec_quality.py` treated any frameless section as an error, and SKILL.md runs it before the build, so a lens document could not be built as instructed. A section can now be marked `"text_only": true`; a video with no frames at all is still an error. Found by the first real run of all three lenses, on Anthropic's 2:54 Intercom customer story.
- **Contact-sheet labels could disagree with the document by a second.** Tile labels dropped the fraction of a second while frame times in the document rounded it, so a frame at 5.8 seconds read 0:05 on the sheet and 0:06 in the document. Both now round.
- **The user's cookies file could be emptied.** yt-dlp rewrites the cookies file it is given when it exits, and a crash or a full disk left it at zero bytes. Best copy now hands yt-dlp a private copy and deletes the copy afterward; a copy left by a run that was killed is cleared at the start of the next run.
- **A bot check was reported as an audio problem.** When YouTube blocked the request, yt-dlp returned only storyboard images and best copy said "No original audio stream satisfies the requested MKV codec requirements". It now says the site asked for a bot check, that this happens most from cloud networks, and suggests running on the user's own computer, cookies, or a local file. "Sign in to confirm you're not a bot" is now classified as a bot check rather than a login requirement.

## [1.13.0] - 2026-11-13

Best-quality copies can now be audio only, and three problems with best-copy downloads are fixed, including one that stopped most single-language YouTube videos from downloading at all.

### Added
- **Audio-only best-copy downloads.** `download.py --best --container audio` saves the original audio track as served (usually m4a or opus) with no re-encode, for music and voiceover references. `--container mp3` converts to mp3 when asked. Audio-only downloads skip the 720p check and report the measured audio codec, bitrate, sample rate and channels, plus a short decode test.

### Changed
- **Best-copy downloads ask the site once.** The format check's details are saved and handed to the download with `--load-info-json`, instead of extracting the page a second time. It starts faster and makes one fewer request, which means fewer bot checks. If the saved stream links are refused (they expire after a few hours), the download falls back to a fresh request.

### Fixed
- **Best-copy failed on single-track videos.** With the default `--audio-lang original`, the download required a track labeled "original", but YouTube adds that label only when a video has several audio tracks, and many other sites never add it. Single-track videos stopped with "No original audio stream satisfies the requested ... codec requirements". When no track is labeled original, the one non-DRC track is now used; on multi-track videos the labeled original still wins. The DRC filter also no longer drops formats that have no track note at all.
- **Best copy ignored `--temp-dir`.** The output template was an absolute path, which makes yt-dlp ignore `--paths`, so partial downloads and merge files were written straight into the destination folder (yt-dlp warned "--paths is ignored"). Partial files now stay in the temp folder and only the finished file is moved into the destination, which matters when the destination is a synced folder such as Dropbox.
- **Best copy could deliver the wrong container.** When a source offers only one combined video-and-audio file (common on old YouTube videos), yt-dlp skipped the merge step, so a request for MKV could arrive as an .mp4. The file is now remuxed into the requested container, without re-encoding.

## [1.12.0] - 2026-11-11

Better frames and analysis with a purpose: contact sheets are numbered, frame picks stop repeating the same shot, and the skill can write a filmmaker breakdown, a content summary or a reference review.

### Added
- **Analysis lenses.** The skill can now write for a specific purpose: a **filmmaker breakdown** (structure by beats, coverage, composition, light, editing pace, graphics, with "How it was built" and "What to borrow" sections), a **content summary** (what the video says and shows, with key points and open questions), or a **reference review** (audience, message, proof, brand presence, and an assessment kept apart from observation). `references/lenses.md` holds the guidance, including the limits every lens must state: frames are samples, motion is inferred, and sound was not heard. The lens is inferred from the request, and asked about only when unclear.
- **Frame times in the document.** Each frame's time is printed in front of its caption, so a reader can find the moment in the video. `"show_timestamps": false` in the spec turns it off.
- **Numbered contact sheets.** Every tile now shows its tile number and its time in the video, so a frame can be named by reading it off the sheet. The labels are small images the skill draws itself and ffmpeg overlays, so they need no font and work with ffmpeg builds that cannot draw text (Homebrew's, for one). If labelling ever fails, the sheet is built without labels as before, and the manifest's `contact_sheet.labeled` says which.
- **Pick frames by tile.** `select_frames.py --tiles 1:4,2:59` returns the path and timestamps for exactly those tiles, so swapping a frame no longer means reading the full manifest by hand. Each pick in the helper's output now carries a `tile` field.

### Changed
- **Analysis downloads take the best-looking stream at their resolution.** Within the width budget, yt-dlp's default ranking put codec family above bitrate and chose the smallest AV1 stream (48 kbps on one 240p source), which gave soft, blocky frames. The pipeline now ranks by resolution, then bitrate. Downloads are somewhat larger; the resolution cap is unchanged.
- **Frame picks no longer repeat the same shot.** `select_frames.py` still spreads its picks across the video, but swaps out any pick that looks nearly identical to one already chosen, and skips near-blank frames. On a 15-minute talk filmed mostly from one camera, 20 picks went from 17 near-identical podium shots to 7, with the cutaways and wide shots in their place; on a 10-minute short film, 12 picks went from 3 credits frames to 1. Frames are compared as tiny thumbnails made by ffmpeg, in well under a second, with no new dependencies. `--even` gives the previous even spacing, which is also the automatic fallback when frames cannot be compared.

### Fixed
- **Caption transcripts no longer repeat every phrase.** YouTube's rolling auto-captions repeat the previous line at the top of each new cue. Only whole-cue repeats were removed, so `transcript.txt` and the manifest held most phrases twice. The parser now keeps only the lines that are new in each cue.
- **Words after a blank caption row were dropped.** A cue whose first row was a single space was read as empty, losing the words on its second row.

## [1.11.0] - 2026-11-10

The skill now runs on Windows as well as macOS and Linux, its instructions are split into a short core plus reference files, and nothing in them assumes a particular agent, machine or storage service.

### Added
- **Setup installs missing tools on Windows.** `setup.py` used to print install commands on Windows and stop. It now installs yt-dlp with pip and ffmpeg, Node.js and Deno with winget, then falls back to the printed commands for anything that fails. Tools installed a moment ago are found even though the running terminal's PATH does not include them yet.
- **CI now runs on macOS and Windows.** A new job runs the test suite, `setup.py`, and a full local-file pipeline through the Word document build on real macOS and Windows machines, so setup and path handling are checked outside Linux.

### Removed
- **The GitHub Copilot Word canvas review step.** It only worked inside Copilot. The README's Copilot CLI section went with it.

### Changed
- **SKILL.md is split into a short core plus reference files.** The core dropped from about 39 KB to about 19 KB and now covers only the common path: choosing a mode, setup, the questions to ask, processing, previewing, writing, and building the document. Detail moved, mostly word for word, into `references/`: `downloads.md`, `environments.md`, `docx-spec.md`, `pipeline-options.md` and `oft-export.md`. An agent reads those only when the situation calls for them.
- **The instructions no longer assume one agent, machine or storage service.** Mentions of a specific desktop workspace, a specific cloud folder, agent-specific question tools and file-link formats are replaced with neutral wording ("ask the user", "deliver the file path", "the folder the user chose"). Situations that only arise in some environments (per-command time limits, sandboxes, datacenter networks, synced folders, Windows) are described generically in `references/environments.md`.
- **`process.py` is the one documented entry point.** `run_guarded_pipeline.py` stays in the repo but is no longer presented as an alternative in SKILL.md.
- The delivery questions are now Step 7 and the single document build is Step 8, so the order on the page matches the order of work.
- **Step 0 no longer assumes a particular agent.** The skill folder resolves from `SKILL_DIR` if already set, then `CLAUDE_SKILL_DIR`, then `COPILOT_SKILL_DIR`, then the folder `SKILL.md` lives in. The README describes the skill as agent-neutral.

### Fixed
- **Step 0's skill-folder snippet could silently point at the wrong folder.** In a shell where no agent variable is set, it resolved to the current directory with no error. It now leaves the value empty for the agent to fill in and checks that the folder contains the scripts.
- **Instruction gaps found by an independent cold run.** SKILL.md no longer contradicts itself about where frame paths may come from; it explains how to quote machine captions safely, where the downloaded video is kept, that chunks overlap, which spec fields are not printed, and where the document should be saved. The frame-count question may now wait until the duration is known. `references/downloads.md` explains how to tell a low-resolution source from a degraded download and which yt-dlp warnings are safe.
- **Sections no longer break apart across pages in the Word document.** A heading stays with its text, the text stays with its first frames, an image stays with its caption, and a side-by-side pair of frames never splits across pages. Rows of a side-by-side section still flow from page to page, so long sections do not leave pages half empty.
- **Suggested document names end on a whole word.** Long titles were cut mid-word (`...-short-fi-analysis.docx`); the name now backs up to the previous word.
- SKILL.md now says how to swap in a different frame from the contact sheet, and not to spend more than one frame on end credits.
- **Setup no longer crashes on Windows.** `setup.py` and `build-docx.js` ran `npm` by its bare name, which Windows cannot launch (it is `npm.cmd` there), so installing the Word document module failed with `FileNotFoundError`. Both now launch it in a way that works on Windows.
- **Contact sheets now build on Windows.** ffmpeg builds for Windows have no glob support, so tiling failed with "globbing is not supported". Frames are passed to ffmpeg as an explicit list there, and as a fallback on any other build without globbing. The resulting sheet is byte-identical.
- Setup no longer prints a `chmod 600` warning for the `.env` file on Windows, where it does not apply.
- Three tests assumed POSIX paths and permission bits and failed on Windows.
- SKILL.md described `status.json` twice in the per-video outputs list; the two bullets are now one.
- SKILL.md's bundled-runtime list now includes `ytdlp.py`, `health_check.py`, `export_oft.py`, and `mcp_server.py`.
- Removed a compiled `scripts/__pycache__/frames.cpython-310.pyc` that was committed by mistake.

## [1.10.0] - 2026-11-05

### Added
- **yt-dlp updates itself when YouTube breaks it.** When a download, caption fetch, caption listing, or best-copy format check fails in a way that points at an out-of-date yt-dlp (signature or n-challenge extraction errors, "Requested format is not available", SABR warnings, or a 360p-only result), the skill updates yt-dlp to the latest stable build and retries, then tries the nightly build. It uses the same install method yt-dlp came from (pipx, pip, Homebrew, or the standalone binary), only counts an update when the version actually changed, and tries each channel at most once per run. Login walls, bot checks, private or members-only videos, region locks, and rate limits never trigger an update. `ANALYZE_VIDEO_NO_YTDLP_UPDATE=1` turns it off.
- **yt-dlp version tracking.** `.source.json` records the yt-dlp version and JavaScript runtime that produced each download, and best-copy results report them. `setup.py --json` reports the installed version, its age, and its install method; `setup.py --check` prints a one-line note (still exit 0) when yt-dlp is more than 45 days old. New `setup.py --update-ytdlp [--nightly]` updates on request.
- **YouTube health check.** `scripts/health_check.py` asks YouTube which formats a known 1080p video offers, without downloading, and reports the best height, client, yt-dlp version, JS runtime, and any problems as JSON (exit 1 when full quality is gone). It applies the same update-and-retry policy as real downloads.
- **Direct media links work without yt-dlp.** URLs that point straight at a media file or an HLS/DASH manifest are fetched with ffmpeg when yt-dlp is missing or fails. Download failures now end with a clear fallback: download the video yourself and re-run with the local file path.
- **Minimal MCP server.** `scripts/mcp_server.py` exposes `prepare`, `captions`, `validate` and `get_image` tools over stdio so any MCP client can drive the existing scripts. It shells out to the same CLIs, so behavior matches the skill. Requires the optional `mcp<2` package; nothing else changes if it is not installed.
- **Optional Open Filmmaker Toolkit project export.** `scripts/export_oft.py` converts an analysis spec into a version 1 `.oft.json` project with one video asset per source, readable analysis notes, structured timestamped sections, captions, and relative frame paths. It uses schema-compatible asset fields that the Toolkit preserves without a schema change; existing output files are not overwritten.
- **Best-copy download-only mode.** `download.py --best` downloads a local copy without running frame extraction or the docx pipeline, asks for explicit deliverable choices in the skill flow, supports MKV or H.264/AAC-only MP4, prefers original-language audio, optionally saves captions/transcript, and verifies the final file with ffprobe plus a short decode test.
- **JavaScript-enabled YouTube extraction.** Setup checks for Deno or Node.js, installs yt-dlp with its `default` extras, and installs Deno without sudo on Linux when needed. Downloads use JS-enabled player clients and retry detected SABR/degraded results rather than silently accepting 360p.

### Fixed
- `--download-max-width 0` now selects the best available format without retaining the former 720p fallback cap.

### Changed
- **All yt-dlp calls go through `scripts/ytdlp.py`.** Finding yt-dlp, choosing the JavaScript runtime, player-client and cookie arguments, running commands, versioning, and updating now live in one module that `download.py`, `captions.py` (through `download.py`), and `health_check.py` share. Behavior is unchanged apart from the additions above; if yt-dlp ever has to be replaced, only this module changes.
- Analysis downloads prefer HTTP(S)/DASH formats and retry once with a DASH-only selector after a merge failure. The default 854px analysis width budget is unchanged.

## [1.9.0] - 2026-10-24

### Changed
- **Downloads are sized to the frames they feed.** `download.py` asked yt-dlp for the best stream up to 720p, but frames are rendered at `--resolution` pixels wide (512 by default) and the document embeds them at roughly 640 pixels, so every source pixel beyond that was transferred, written to the shared cache, and then discarded by ffmpeg's scaler. Format selection is now capped by source **width** at `max(854, --resolution)`, which picks a 480p stream for a 16:9 video: roughly half to a third of the bytes, with the extracted frames and the document unchanged.

  Capping on width rather than height is what makes this safe for portrait video, where a 9:16 clip needs a taller stream to reach the same frame width; those still select the format they did before. The `width<=?N` filter is non-fatal, so extractors that do not report format widths fall through to the previous 720p selector instead of failing. A higher `--resolution` raises the budget automatically, `--download-max-width N` sets it explicitly, and `--download-max-width 0` restores the old best-available behavior. The `.source.json` marker records the budget a capture was made under, so a cached download is reused only when it is at least as wide as the current request; markers written by earlier versions carry no budget and are still reused, so upgrading never forces a re-download.

- **Parallel frame extraction within a single chunk.** Parallel chunk extraction (1.7.0) only helped videos long enough to be auto-chunked. A video under the 12-minute chunking threshold ran one ffmpeg decode with the rest of the machine idle, and frame extraction is the largest local CPU cost in a run. Each chunk now splits its own extraction into contiguous, fps-grid-aligned sub-ranges that run concurrently, so the common single-chunk case finally uses the whole budget. Measured 2.55x faster on a 10-minute 450 MB 720p source (2.33s to 0.91s wall clock), with a byte-identical frame set.

  Chunk-level and frame-level parallelism share one budget rather than multiplying, so the number of concurrent ffmpeg processes is unchanged and the CPU is never oversubscribed: a fully chunked video still fans out across chunks and does not split further, while a single chunk gets the whole budget. `--jobs N` now sets that shared budget, and `--jobs 1` still forces one ffmpeg at a time.

  Correctness rests on the fact that frame `i` is always at `start + i / fps`, which is exactly what the manifest records, so each sub-range starts on the same global grid and writes directly into the shared frames directory with the right numbering. Splitting is skipped for ranges under 60 seconds, for small frame counts, and whenever the range has no known end, so short videos and the CI integration run take the single-pass path unchanged. If a sub-range fails or under-produces, the resulting gap is detected, the partial frames are discarded, and the whole range is redone in a single pass. The job count is deliberately excluded from the extraction signature, so an interrupted run resumes from cached frames even if it is restarted with a different `--jobs`.
- **YouTube player-client fallback now uses one merged extraction attempt.** Public YouTube requests try `android,ios,web` together, reducing the common case from multiple yt-dlp calls to one while retaining yt-dlp's default-client fallback if no usable video is produced.

### Added
- **Keyframe-only frame sampling (large CPU reduction on long videos).** Frame extraction was the pipeline's dominant CPU cost: ffmpeg decoded every frame of a chunk just so the `fps` filter could keep roughly 100 of them, which for a 600s chunk meant decoding about 15,000 frames to produce 100. `process.py` now measures the source's keyframe interval once per video and, when sampling is sparse enough, extracts with ffmpeg's `-skip_frame nokey` so only keyframes are decoded. On a 300s 720p clip this cut frame-extraction CPU from 8.3s to 0.2s while producing the same 20 frames, all visually distinct. Because chunks are extracted in parallel, freeing that CPU also removes contention between workers.

  The optimization is gated, not unconditional: it only engages when the gap between sampled frames covers at least two keyframes, which guarantees each output frame lands on a distinct keyframe instead of the `fps` filter repeating one, and bounds frame drift at half the sampling interval. Long overview runs sample sparsely and get the speedup; focused `--start`/`--end` runs sample densely and keep a full decode automatically. The interval is measured with an `ffprobe` packet-header read over the first 120s (no decoding, well under a second), using the median inter-keyframe gap so a single scene-cut keyframe cannot skew it; when it cannot be established the full decode is used.

  New `--keyframe-sampling {auto,never,always}` (default `auto`) controls it; `never` reproduces the previous behavior exactly. If keyframe-only extraction yields no frames (a codec or container that exposes no keyframe flags), the chunk is transparently re-extracted with a full decode. Extraction signatures are unchanged for full-decode runs, so existing cached frame directories stay valid. The manifest gains `keyframe_interval_seconds` and a per-chunk `keyframe_sampled`.

### Security
- Updated the `docx` npm dependency from 9.7.1 to 9.14.0, which clears the high-severity `nanoid` advisory (GHSA-28wg-ghj8-5hjv) in the transitive dependency tree.

### Fixed
- **Contact sheets are reused when their source frames and tiling options are unchanged.** Resume and rerun paths avoid retiling valid sheets; changed frames/options, missing or truncated sheets, and `--force` still trigger generation.

## [1.8.0] - 2026-10-05

### Fixed
- **YouTube subtitles silently dropped when a player client's formats were PO-token-gated.** Fetching auto-captions runs yt-dlp under `--skip-download`, but yt-dlp still evaluates media formats first — and when the pinned YouTube player client can only offer formats gated behind a GVS PO token (increasingly the norm for anonymous requests from datacenter IPs), it aborts with a fatal `Requested format is not available` *after* it has already located the subtitle tracks but *before* writing the `.vtt` files. The caption pass then reported "no subtitles" even though captions existed. Every yt-dlp invocation now passes `--ignore-no-formats-error`, which downgrades that abort to a warning so the located subtitles are still written; whether a real video was produced is still decided independently by `_valid_video`, so this never masks a genuine download failure.
- **Single-client fragility on bot-flagged / rate-limited YouTube.** The player-client fallback was android → web, but the default web client needs a PO token for subtitles and android is itself frequently bot-flagged or 429-rate-limited from cloud/datacenter IPs. The chain is now android → **ios** → web across downloads, caption-only fetches, and title lookups: the ios client is a distinct extraction path that commonly succeeds when android is blocked, and it needs no cookies or JavaScript runtime. The `.source.json` marker now records the actual client used (including `ios`) rather than collapsing everything non-android to `web`.
- **Interrupted downloads restarted from zero.** Downloading is the single largest wall-clock step in a run, and the documented recovery path for a runner timeout or a dropped connection is "re-run the exact same command" — but that re-fetched the entire video. yt-dlp streams each format into a `.part` file and resumes it by default, so the bytes were already on disk; `download.py` deleted them at the top of every attempt while clearing stale artifacts, and it wrote its `.source.json` marker only *after* a successful download, so an interrupted run left no proof that the leftovers belonged to that URL. A re-run of an interrupted 1 GB download now continues from where it stopped instead of re-transferring hundreds of megabytes.

  The marker is now written before each attempt (with `complete: false` until the download lands), and in-progress files are preserved when the recorded URL and auth mode match the current request. Everything else is still cleared, so a stale subtitle, `info.json`, or video from a different capture can never be paired with a resumed download. `--force` discards partial data and re-downloads, and an authenticated request still refuses to resume an anonymous capture. Partials are named per format, so yt-dlp only continues the ones matching the format it selects; any leftovers from an abandoned attempt are swept once a download succeeds, keeping them out of the cache size cap.
### Added
- **Captions-only mode: download subtitle files without analyzing the video.** New `scripts/captions.py` fetches caption tracks for one or more URLs with no video download, frames, or `.docx`, and only needs `yt-dlp`. Output is `srt` (default), `vtt`, or a deduped timestamped `txt` transcript (or `all`), named `<title> [<id>].<lang>.<ext>` without overwriting existing files. `--langs` takes codes, yt-dlp regexes, or `all`; `--no-auto` limits to uploader tracks; `--list` shows available manual and auto languages. It reuses the android → ios → web client fallback and the same consent-gated cookie options, and prints a JSON summary of written files. `download.py` gains `fetch_caption_tracks()` and `list_caption_tracks()`; `fetch_captions()` and `process.py --captions-only` keep their existing behavior. SKILL.md documents the new trigger and flow.
- **GitHub Copilot compatibility (cross-tool, non-breaking).** The skill now loads and runs under GitHub Copilot CLI in addition to Claude Code and Codex. Step 0 resolves the skill directory in priority order `COPILOT_SKILL_DIR` → `CLAUDE_SKILL_DIR` → the folder `SKILL.md` lives in (the dirname fallback is unchanged), and the surrounding prose is tool-agnostic. The frontmatter is unchanged: Copilot reads only `name` + `description` and ignores tool-specific keys (`allowed-tools`, `user-invocable`), so Claude/Codex behavior is preserved. The Claude plugin hook (`hooks/hooks.json`, `${CLAUDE_PLUGIN_ROOT}`) is intentionally left as-is because it is off the Copilot run path — Copilot loads the plain `SKILL.md` folder from `~/.copilot/skills/`. A couple of tool-specific doc comments were generalized; the whisper User-Agent and `.skill` packaging (`build-skill.sh`, 200-file cap, `.claude-plugin/` manifests) were deliberately left untouched. README documents Copilot install/discovery.
- **Optional Word-canvas review step (Copilot-only, additive).** After the pipeline builds the final `.docx`, when running under Copilot you can optionally open the document in Copilot's native Word canvas for live review and edits (`replace_text`, `set_paragraph_text`, `set_table_cell`, `insert_paragraph`/`delete_paragraph`, `batch`, re-verified with `get_model`). It is fully optional and degrades gracefully: under Claude, Codex, a headless shell, or CI the step is skipped silently and delivery falls back to the existing `computer://` link plus optional PDF. The headless `build-docx.js` generator and default behavior are unchanged. — it decodes the whole video's audio, uploads it, and pays for a Whisper API call — and nothing reused the result. The documented recovery path for an interrupted run is "re-run the exact same command", and a focused re-run normally lands in a *different* out-dir, so neither the extracted audio nor the API response was reused and every repeat run paid full price again. Successful transcriptions are now cached at `~/.cache/analyze-video/transcripts/`, and a repeat run skips the audio extraction and the upload entirely.

  Entries are keyed by the source file's size and mtime plus the requested `--start`/`--end` range and the backend/model, so a re-downloaded or edited video re-transcribes rather than serving a stale transcript. Keying on file identity instead of path means a cached download reused from a different out-dir still hits. The stored signature is re-verified on read, so a hash collision or an older cache format is treated as a miss. Writes go through a temp file and `os.replace()`, so a run killed mid-write cannot leave a truncated entry. Cache misses, unreadable files, and read-only sandboxes all fall back to transcribing as before.

  `--force` re-transcribes and overwrites the entry; `--no-download-cache` opts out entirely for a self-contained run. Entries are small, so they are kept for 90 days (`ANALYZE_VIDEO_TRANSCRIPT_CACHE_MAX_AGE_DAYS`, `0` disables), pruned at the end of each run alongside the download cache, and removed by `setup.py --clear-cache`.

## [1.7.0] - 2026-08-01

Performance release: parallel chunk extraction plus a pass over the hot paths, and a transcript fix for focused Whisper runs. Discovery and sharing improvements.

### Added
- **Parallel chunk extraction.** `process.py` now extracts auto-chunked videos several chunks at a time instead of strictly one after another, cutting wall-clock time on long videos (measured ~1.9x faster on a 40-minute 720p source). Concurrency is auto-picked from the core count and capped at 4; the new `--jobs N` flag overrides it, and `--jobs 1` restores the sequential path. Manifest output is byte-identical either way, and `status.json` / `manifest_partial.json` still advance as an ordered chunk prefix so resume behavior is unchanged.
- **`SegmentIndex` for transcript lookups.** `transcribe.py` gained a reusable binary-search index over time-sorted segments, with `range_indices()` and `filter_range()`. It refuses to build on unsorted input so callers fall back to a linear scan rather than silently returning wrong slices.
- README landing-page refresh with a stronger value proposition, CI badge, install-in-60-seconds flow, Copilot App/manual workflow notes, and search-friendly phrases.
- Lightweight SVG preview image for the README.
- `docs/SHARING.md` with launch checklist, demo script, community sharing plan, trust/safety language, and copy/paste posts.

### Fixed
- **Focused Whisper runs lost their transcript.** With `--start`/`--end` on a captionless video, audio is trimmed before upload, so Whisper returned timestamps starting at 0 while the rest of the pipeline works in absolute video time. Every chunk's `transcript_slice` came back empty even though the audio transcribed correctly. Whisper segments from a focused run are now re-based onto the full video's timeline.

### Changed
- **Transcript slicing is no longer quadratic.** Per-chunk slicing did a linear filter plus two more full identity scans to recover indices, making it O(chunks x segments). It now goes through a `SegmentIndex` built once per run (measured 1.8x faster on a 2-hour transcript, 4.5x on a 5-hour one).
- **`_patch_manifest_transcript` computes each slice once.** It previously recomputed every chunk's slice separately for `manifest.json` and `manifest_lite.json`; results are now cached by range and reused.
- **Download-cache maintenance walks each entry once.** `clear_downloads()` listed the cache twice and sized each entry up to three times, and `prune_downloads()` re-measured inside `_remove()` despite already holding the sizes. Sizing is a full recursive walk over multi-GB video directories, so these are now measured once and reused.
- **Narrower `ffprobe` query.** `get_metadata()` asked for every stream and format entry but reads a handful of fields; it now requests only those (~90% smaller JSON payload, identical results).
- **Fewer directory listings during extraction.** The frames directory was globbed up to three times per chunk (twice in `extract()`, once in `make_contact_sheet()`); the listing is now shared.
- **Single-pass promo keyword matching.** `detect_trailing_promo()` scanned each tail phrase against 14 keywords separately; it now uses one compiled alternation regex.

## [1.6.3] - 2026-06-10

Patch release focused on fail-fast guardrails that prevent mixed-host, stale-spec, and timeout-planning mistakes before a long run starts.

### Added
- **Host fingerprint state helpers.** Added `scripts/host_env.py` so setup can persist host identity and process can verify it is running on the same host context.
- **Guarded pipeline entrypoint.** Added `scripts/run_guarded_pipeline.py` to run setup preflight, process, frame-selection proof, optional spec validation/quality lint, and docx build in one enforced sequence.
- **Spec quality linter.** Added `scripts/lint_spec_quality.py` to catch weak sections before docx build (missing sections/frames and low-signal body/caption warnings).
- **Coverage for new guardrails.** Added `tests/test_host_env.py` and `tests/test_lint_spec_quality.py`, plus timeout-planning tests in `tests/test_process.py`.

### Changed
- **Setup now records host state.** `scripts/setup.py --check` and install paths now write setup host state, and JSON status now reports current and last setup host fingerprints.
- **Process now enforces setup/process host consistency.** `scripts/process.py` now fails early when setup state is missing or from a different host, unless explicitly overridden with `--allow-host-mismatch`.
- **Timeout planning gate.** `scripts/process.py` now supports `--runner-timeout-seconds` and `--expected-duration-minutes` to fail fast when an unfocused run is unlikely to finish in the current runner budget.
- **Workflow docs now include guarded/linted build path.** `SKILL.md` now documents `run_guarded_pipeline.py` and requires both path validation and quality lint before `build-docx.js`.
- **README script inventory updated.** `README.md` now documents the new runtime guard/validation scripts.

## [1.6.2] - 2026-06-10

Patch release focused on workflow hardening for mixed-host execution and safer docx spec builds.

### Added
- **Pre-build spec path validator.** Added `scripts/validate_spec_paths.py` to verify that all frame, contact-sheet, and transcript file paths referenced by `spec.json` are absolute and exist before running `build-docx.js`.
- **Spec-validator test coverage.** Added `tests/test_validate_spec_paths.py` with pass/fail cases for existing paths, missing files, and relative paths.

### Changed
- **SKILL workflow contract for host/sandbox runs.** `SKILL.md` now explicitly requires setup and processing to run on the same host environment, with a host-side `setup.py --check` revalidation step before processing when execution context changes.
- **Long-run execution guidance.** `SKILL.md` now documents that short-timeout shells should not be used for long video processing and directs long runs to a host-side tool.
- **Frame-selection and build gating hardening.** `SKILL.md` now requires running `select_frames.py` in the current session, and requires running `validate_spec_paths.py` before invoking `build-docx.js`.
- **Failure-mode guidance expansion.** Added explicit troubleshooting for setup/process host mismatch, PATH drift after Linux installs, and stale prior-session frame paths.

## [1.6.1] - 2026-06-10

Patch release focused on local-file workflows when the original source was a URL.

### Added
- **`--source-url` for local-file runs.** `process.py` now accepts `--source-url <original-url>` when `--source` is a local video file, so the pipeline can recover missing metadata from the original remote source.
- **Automatic transcript recovery from `--source-url`.** If a local-file run has no transcript after the normal caption/Whisper path, `process.py` now fetches captions from `--source-url` (without re-downloading media) and writes `transcript.txt` before manifest output.
- **Remote title recovery helper.** `download.py` adds `fetch_title()` (yt-dlp, android-first for public YouTube) so local placeholder titles can be replaced with the real video title.

### Changed
- **Title fallback for local files.** When local metadata title looks like a filename placeholder (for example `video.mp4`), `process.py` now recovers the remote title from `--source-url` and uses it for `suggested_docx_name`.
- **SKILL.md path consistency.** Command examples now consistently use `"$SKILL_DIR/scripts/..."` and explicitly warn against hardcoding `~/.cache/analyze-video/scripts/...`.

## [1.6.0] - 2026-06-08

Reliability fixes driven by a real-world YouTube run inside a Linux sandbox: bot detection on cloud IPs, the 256 KB manifest Read limit, and transcript gaps on locally-downloaded files.

### Added
- **Android-first YouTube downloads.** For public YouTube URLs, `download.py` now leads with the android player client (`--extractor-args youtube:player-client=android`), which bypasses YouTube's n-challenge without a JavaScript runtime and avoids the 403s the default web client hits from server/cloud IPs. If it can't produce a usable video, it retries once with the web client. The same client is applied to the subtitle pass. When cookies are supplied, the authenticated web session is honored instead (the android client ignores cookies).
- **`--captions-only` retrofit mode.** `process.py --captions-only --source <url> --out-dir <dir>` fetches auto-subtitles and writes `transcript.txt` without re-downloading or re-extracting the video, then patches any existing `manifest(_lite).json` transcript fields (including per-chunk slices). This recovers a transcript for an output directory whose video was processed from a separately downloaded local file.

### Changed
- **Slimmer `manifest_lite.json`.** The lite manifest no longer carries per-frame arrays (it already dropped transcript text). On long videos those arrays could push the file past the 256 KB Read-tool limit. `select_frames.py` now transparently loads the full `manifest.json` (via the lite file's `manifest_path` pointer or a sibling) to read frame paths, so the existing invocation keeps working.
- **Download cache lease is always released.** The pipeline now runs cache `end_use` + prune in a `finally`, so a failed download (more likely now that there are two attempts) can't leave an `.in_use` lease protecting a cache entry from eviction until its TTL.
- **Auth-aware cache reuse.** A cached anonymous download is no longer served to a later cookie-authenticated request for the same URL; the `.source.json` marker now records the auth mode and client.

### Docs
- SKILL.md documents the android-first fallback, the `--cookies-from-browser` same-OS caveat (run yt-dlp host-side in a sandbox), the preference for pip/pipx yt-dlp over a frozen binary, the `--captions-only` recovery step, and the real chunk schema field names (`index`, `start_formatted`, `end_formatted`).

## [1.5.0] - 2026-06-08

### Added
- **Self-managing download cache.** The shared download cache (`~/.cache/analyze-video/downloads/`) no longer grows without bound. At the end of each run, `process.py` evicts entries older than 14 days and trims the total back under 5 GB (least-recently-used first), never removing the download the current run (or a concurrent run, via an `.in_use` lease) depends on. Limits are tunable with `ANALYZE_VIDEO_CACHE_MAX_AGE_DAYS` and `ANALYZE_VIDEO_CACHE_MAX_GB` (either set to `0` disables that limit).
- **Manual cache clear.** `setup.py --clear-cache` wipes every cached download (reporting how much was freed) and leaves the `docx` module cache untouched. `setup.py --json` now reports `download_cache_bytes`.

### Changed
- Cache maintenance is intentionally strict: it only ever deletes directories directly under the downloads cache whose names are 16-character hex cache keys, and refuses to operate if that path is a symlink, so unrelated data (including the sibling `docx` `node_modules` cache) is never at risk.

## [1.4.0] - 2026-06-08

Robustness fixes for constrained/sandboxed environments, driven by a batch of real-world run reports. Adds a constrained-Linux integration test to catch these seams in CI.

### Added
- **PATH-robust tool resolution.** A shared `resolve_tool()` finds `ffmpeg`, `ffprobe`, and `yt-dlp` even when they're installed in a user-local bin (`~/.local/bin`, the Python userbase) that isn't on `PATH`, and the pipeline now invokes them by absolute path. This fixes "tool installed but invisible" failures after `pip install --user` / `pipx`.
- **Auto-install on Linux.** `setup.py` now runs the no-sudo installs itself (`yt-dlp` via `pipx`/`pip --user`, with a PEP 668 `--break-system-packages` fallback; the `docx` npm module into the per-user cache) instead of only printing commands. It prints exact `export PATH=...` hints when a tool lands off `PATH`, and sudo hints only for packages that need root (`ffmpeg`, Node.js/npm).
- **Constrained-environment integration test.** A new CI job makes the skill directory read-only, runs the real pipeline on a synthetic local video, and builds the document, asserting the `docx` module self-installs into the writable cache. This catches environment/integration seams that mocked unit tests can't.

### Changed
- **`docx` installs into the per-user cache when the skill dir is read-only.** `setup.py` now installs `docx` into `~/.cache/analyze-video` (matching what `build-docx.js` already does) when `scripts/` isn't writable, instead of silently failing against a read-only mount.
- **Compact contact-sheet appendix.** Contact sheets in the document appendix are now sized so about two fit per page, instead of one sheet ballooning to a full page each.
- **Hardened delivery gate.** SKILL.md Step 8 now makes the "include contact sheets / transcript?" question a mandatory, explicit gate before the single document build, so appendices are never added without asking.

### Docs
- SKILL.md documents skill-directory resolution when `CLAUDE_SKILL_DIR` is unset, the setup exit-code contract (0 = ready, non-zero = not ready), and the harmless yt-dlp "no JavaScript runtime" warning.

## [1.3.0] - 2026-06-08

### Added
- **Source recorded in the document.** Each video's analysis now shows a readable "Source:" line (the original URL or local path) directly under its title, so the finished document records exactly what was analyzed. Driven by a new per-video `source` spec field.
- **Standalone transcript file.** When a transcript is available, `process.py` writes a human-readable `transcript.txt` (`[mm:ss] text` per line) next to the manifest and exposes its location as `transcript_path`.
- **Optional transcript appendix.** `build-docx.js` accepts an `appendix_transcript` array; each entry points at a `transcript.txt` by `path` (the builder reads the file directly, so long transcripts don't bloat the spec) with inline `lines`/`text` as a fallback.
- **Keep-artifacts options.** At delivery the skill now offers to include the contact sheet(s) and/or the full transcript as in-document appendices, and to keep standalone copies (slug-named, collision-safe) next to the finished document even when the working files are cleaned up.

## [1.2.1] - 2026-06-08

### Added
- **Title-based output naming.** The produced Word document is now named after the video(s) analyzed plus the word "analysis" (for example `how-to-bake-bread-analysis.docx`) instead of a generic `output.docx`. `process.py` emits a ready-made, slug-safe `suggested_docx_name` in the manifest (falling back to the source's basename when a title isn't available), and SKILL.md instructs the builder to use it, including a combined name for multi-video documents.

## [1.1.0] - 2026-06-08

Reliability fixes for long videos in sandboxed environments, a shared download cache, and a 2-up document layout. Driven by a second real-world run report.

### Added
- **Shared download cache:** a URL is now downloaded once into `~/.cache/analyze-video/downloads/<url-hash>/` and reused across runs, so a focused `--start`/`--end` rerun (even in a different `--out-dir`) no longer re-downloads the whole video. The full video is always fetched, so timestamps stay correct. New `process.py --no-download-cache` keeps the source under the out-dir instead; `--force` refreshes a cached download.
- **2-up document layout:** `build-docx.js` accepts a `frame_layout` spec field (`"1up"` default, or `"2up"` for side-by-side frame pairs in a borderless table). Settable at the spec, video, or section level. Captions and required alt text are preserved in both layouts.
- **Interrupted-run visibility:** `status.json` now records the in-flight `current_chunk` (written before extraction starts) and a `resume_hint`, and chunked runs print a "re-run to resume" note, so a timeout makes it obvious that re-running continues from where it stopped.

### Changed
- **Frames now extract into a signature-keyed subdirectory** (`chunks/chunk_N/frames/<sig>/`). Each distinct extraction configuration gets its own directory, so a re-run never has to delete a previous run's files and stale frames from an earlier run can't pollute the result. Always use the manifest's `absolute_path` to locate frames.
- `setup.py` now detects an installed `docx` module across all the locations the builder actually checks (`DOCX_NODE_MODULES`, `NODE_PATH`, `scripts/node_modules`, `~/.cache/analyze-video/node_modules`, and Node's default resolution), and prints an honest "docx pending" note instead of implying everything is ready when it can't be found.

### Fixed
- **Resume no longer crashes with `PermissionError` after a timeout.** Environments that forbid cross-session file deletion previously hard-crashed when a resume tried to clear a prior run's frames. Frame extraction no longer deletes across runs at all (different configs use different directories; identical configs are safely overwritten by ffmpeg).
- A stale subtitle or `info.json` left in the download cache can no longer be paired with a freshly downloaded video (prior artifacts are cleared before each re-download).

## [1.0.0] — 2026-06-07

First stable release. Reliability, resume, and real-world failure-handling overhaul driven by a production run report.

### Added
- **Resume support:** frame extraction now skips re-extraction when a chunk's frames already exist and the source video plus extraction parameters are unchanged (signature-based check). Use `process.py --force` to re-extract from scratch.
- **Local sidecar pickup:** a co-located subtitle (`<video>.en.vtt`, `<video>.*.vtt`, or a lone `.vtt` paired with a single video) and a co-located `<video>.info.json` are now used for captions, title, uploader, and source URL when analyzing a local file.
- **Trailing promo/outro detection:** `detect_trailing_promo()` flags repeated end cards and static outros. New opt-in `process.py --trim-static-outro` trims the detected promo from analysis, but only for high-confidence detections so quiet legitimate endings are reported, never silently dropped.
- **Progress and partial output:** `status.json` is written per stage and `manifest_partial.json` is emitted after each chunk (removed on success), so a run killed by a timeout leaves a clear record of how far it got.
- **Contact-sheet appendix:** `build-docx.js` accepts an optional `appendix_contact_sheets` spec field that renders the chunk contact sheets as a visual appendix in the docx.
- **Re-download guard:** a `.source.json` marker records the source URL so a cached download is reused only when it matches the requested URL.
- Tests for resume, sidecar resolution, promo detection, status/partial-manifest writes, and stem-matching edge cases.

### Changed
- `build-docx.js` resolves the `docx` module across `DOCX_NODE_MODULES`, `NODE_PATH`, `scripts/node_modules`, and `~/.cache/analyze-video`, falling back to a cache-dir install only as a last resort. This fixes silent `EACCES` failures when the skill directory is mounted read-only.
- `SKILL.md` documents the new outputs (`status.json`, `manifest_partial.json`), resuming, promo trimming, the docx `NODE_PATH` guidance, and the contact-sheet appendix prompt.

### Fixed
- Local files no longer lose their downloaded subtitle or report the bare filename as the title.
- Frame extraction no longer wipes and re-extracts every chunk on each run, which previously prevented long videos from ever completing in a single pass.
## [0.4.0] — 2026-06-03

Safety, failure-mode, and documentation alignment release.

### Added
- Blocked-download classification for common yt-dlp failures, including login/bot checks, 403/429s, age gates, members-only/private access, and geo restrictions.
- User-authorized retry options via `process.py --cookies-from-browser <browser>` and `--cookies <file>`.
- Focused Whisper extraction: `--start`/`--end` ranges now upload only the focused audio instead of the full video audio.
- Whisper audio size guard with a clear focused-range fallback message.
- Tests for download failure classification, no-key setup readiness, and focused audio extraction.

### Changed
- `SKILL.md` now matches the actual schema v3 pipeline: `manifest_lite.json`, chunked contact sheets, `select_frames.py`, and JSON-spec docx generation via `scripts/build-docx.js`.
- `setup.py --check` treats missing Whisper keys as a degraded-but-ready state when required local dependencies are present.
- README privacy/failure guidance now distinguishes authorized browser-cookie use from bot-detection evasion.

### Fixed
- `SKILL.md` license metadata now matches the AGPL-3.0 license used by the repository.
- `process.py` documentation now correctly identifies manifest schema version 3.

## [0.3.0] — 2026-06-01

Skill-definition and documentation alignment for the v2 workflow.

### Changed
- `SKILL.md` replaced with the new v2 spec content.
- README updated to reflect the merged `/watch` + `/analyze-video` workflow and current guidance.

## [0.2.0] — 2026-05-06

Major UX, ergonomics, and token-budget overhaul.

### Added
- `scripts/select_frames.py` — encapsulates the proportional-distribution + min-1-per-chunk frame-selection algorithm so the skill no longer derives it inline.
- `manifest_lite.json` — slim per-video manifest (no transcript text) emitted alongside the full `manifest.json` for cheap default reads.
- `manifest.docx_image_dimensions` — pre-computed docx image dimensions per video (no more cheat-sheet lookup in SKILL.md).
- `process.py --quick` — quick mode (lower frame budget, signals the skill to skip the contact-sheet preview step via `manifest.quick_mode`).
- `setup.py --set-key <groq|openai> <KEY>` — write Whisper keys safely from the command line.
- `setup.py --install-docx` — install the npm `docx` module once into `scripts/node_modules/` so per-session `npm init && npm install` is no longer needed.
- Node.js + npm added to `setup.py` preflight checks.
- `templates/caption_guide.md` — extracted caption style guide; SKILL.md points to it at write-time only.
- Whisper auto-fallback: when both keys are present and `--whisper` is not pinned, `process.py` automatically falls back from Groq to OpenAI on backend failure.
- `audio.mp3` is reused on re-runs against the same `--out-dir` (no re-extraction).
- Per-video failure handling documented for batch mode in SKILL.md.

### Changed
- **BREAKING (manifest schema_version 3):** transcript text now lives only at `manifest.transcript_segments` (top level). Per-chunk `transcript_slice` carries `{start_index, end_index, segment_count}` index pointers into that array. `transcript.formatted` strings dropped (agent formats on demand).
- Per-frame `path` field (relative) dropped; only `absolute_path` remains.
- Per-chunk `extraction.{fps,target_frames,frame_resolution_width,max_frames_cap}` debug fields dropped; `frame_count` promoted to chunk top-level.
- `process.py` now prints the path to `manifest_lite.json` on stdout (full manifest path is recorded inside it).
- Contact-sheet `tile_width` is auto-picked by chunk frame count (256 / 200 / 160 px) unless `--contact-sheet-tile-width` overrides.
- `scripts/build-docx.js` rewritten as a JSON-spec consumer (`--spec spec.json`); `templates/build.js.template` removed. The skill no longer hand-writes JavaScript at runtime.
- `commands/analyze-video.md` rewritten for v2 (no more `/watch` references).
- SessionStart hook (`hooks/scripts/check-node.sh`) is now silent in all cases (preflight is the single source of truth).
- SKILL.md trimmed (~30 lines): frame-selection pseudocode replaced by `select_frames.py`, aspect-ratio cheat sheet replaced by `docx_image_dimensions`, caption guide and docx rules moved to sidecar files.
- `commands/`, README structure, `plugin.json`, and `marketplace.json` descriptions all aligned with v2 (no `/watch` mentions).
- Plugin version bumped to `0.2.0`.

### Removed
- `templates/build.js.template` (replaced by JSON-spec builder).
- `transcript.formatted` rendered strings from the manifest.

## [0.1.0] — 2026-04-30

Initial release.

### Added
- `/analyze-video` slash command for Claude Code plugin mode.
- Plugin packaging: `.claude-plugin/`, `.codex-plugin/`, `commands/`.
- `scripts/build-docx.js` — reusable Node.js docx builder template with helpers for headings, body text, image embedding, and captions.
- `scripts/build-skill.sh` — builds `dist/analyze-video.skill` for claude.ai upload.
- SessionStart hook to verify Node.js availability.
- `.github/workflows/release.yml` — auto-builds and attaches `.skill` to GitHub releases on tag push.
- `.gitignore`, `.gitattributes`, `CHANGELOG.md`.
- Multi-surface install instructions in README.
