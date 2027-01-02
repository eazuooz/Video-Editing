# Dubbed audio tracks

Tools for rule `upload-dub-tracks-v1` in [YOUTUBE_PUBLISHING.md](../../../docs/YOUTUBE_PUBLISHING.md).

| Step | Tool | Result |
|---|---|---|
| Speak every line | `dub_voice.py job.json <audioDir>` | one take per line and language; waits for the shared graphics card lease |
| Read back | `dub_check.py job.json <audioDir> report.json` | lines that do not match the script |
| Fit to the video | `dub_track.py job.json <audioDir> <workDir>` | `<lang>.voice.wav`, as long as the video |
| Loudness | `dub_levels.py <workDir>` | step between lines and drift inside a line |

`job.json`: `{"id", "duration", "units": {"en": [{"start", "end", "text"}]}}`, one unit per Korean line, times in seconds of the finished video.
The narration is then mixed over the video's own game sound and music, never over the finished Korean mix.
`elden35/` holds the batch version for the 35 Elden Ring Shorts: one job for all Shorts (`build_src.py`, `make_job.py`, `check_text.py`), voices in turns of eight minutes (`voices.sh`), the mix over each Short's own sound (`mix.py`) and the comparison with the uploaded videos (`verify.py`).
`next6/` does the same for four mechanics Shorts, a Gemini Short and the GPT-Ada video: `beds.py` finds each video's sound parts, and `mix.py` repeats that video's original sound recipe with the new voice (`mix.py ko` rebuilds the Korean sound to prove the recipe, `cmp.py` measures the difference: −53 to −58 dB).
`shorts50/` is for Shorts whose own sound parts no longer exist: sentences and times come from the Korean subtitles in Studio, `unmix.py` takes the voice out of the downloaded video (Demucs 4.1.0, model `955717e8`, in its own environment on the media drive), and `mix.py` puts the new voice over the rest, as loud as the Korean one was.
Order: files as `download/<id>.mp4`, `unmix.py cuda` (about two minutes of graphics card time for 57 minutes of video), then `mixall.sh`. Before uploading, `leak.py` compares the loudness of the rest while the voice speaks and in pauses, and `bedcheck.py` lets speech recognition read the rest: of 844 lines one was still half readable, at -73 dB. What stays loud is drums and game effects.
Downloading from Studio: in the user's Chrome "오프라인 저장" saves without a window into the folder set in Chrome; the built-in browser opens a Windows save window that only the user can answer. The file name is the title, so match files by click order, title and length, and move them out of that folder at once.
Uploading many tracks: a script in each Studio page opens the dialog and checks language and file name, and one helper per page only hands over the files. Five pages took 22 minutes for 350 tracks.
Reading the states later: a Studio page that stays open keeps showing old states ("처리 중") for hours. Load the language page of each video afresh before counting.
Of the first 375 tracks 12 stayed at 95%: the same 12 after 8.5 and after 19 hours. Deleted and uploaded again with the approval of the user, all 12 were published within 80 minutes. If a track is still at 95% after about nine hours, ask at once instead of waiting longer.
While `shared/output/DUB_TRACKS_HOLD` exists, `dub_voice.py` and `dub_check.py` leave the graphics card to other projects. Create it when another project asks for a turn and delete it afterwards.
`dub_voice.py --redo` silently ignores languages that are missing from the job file, so name the job that holds them.
Media, scripts of private videos and reports stay on the media drive, not in this repository.

Measured on 2026-12-26 with the first video (6:20, nine languages):

- Full voice prompt (Korean reference with its text): read-back similarity en 0.98, es 0.97, pt 0.94, ru 0.94, it 0.94, de 0.92, ja 0.80, fr 0.77, zh 0.03.
- Timbre only, eight lines each: zh 0.97, fr 0.97, de 1.0, ja 1.0. This is the default now.
- Batches of eight need 0.5 to 0.65 seconds of work per second of speech on the RTX 5070 Ti.
- The browser tool takes files up to 10 MB: MP3 at 192 kbps fits about seven minutes.

Uploading (2026-12-28, 41 videos, 287 tracks and 20 Japanese ones in place of failed automatic dubs; `upload-receipt-20261228.json`):

- Copy the finished files to `shared/output/dub-upload/` (ignored by Git) first. Files outside the project folder need an approval for every upload.
- Skip a language whose row already shows an automatic dub. Its draft is never deleted.
- Viewers do not hear an automatic dub while it is a draft, and publishing it needs the yes of the user. The button: language dialog, menu of the audio row, "게시", then "업데이트". The row reads "게시 중…" and later "게시됨". On 2027-01-02 all 202 drafts of the 89 Shorts and videos were published this way (87 English, 30 Japanese, 85 Indonesian); about 16 seconds each. Two tabs with different videos, called in turn, doubled the speed. In a hidden browser pane a page slows down after a few minutes unless a script call is running in it.
- After the upload a row shows "처리 중… 95%" for up to ten minutes, then "게시됨". Open every page again: about 3 of 100 tracks stay at 95% or end as "처리 실패" although the file is sound. Some need 40 minutes or more. Five tracks that still read 95% after 80 minutes were "게시됨" five and a half hours later without any action, so wait several hours and look again before replacing a track that is still processing.
- A failed or stuck row offers only "삭제". Ask the user before deleting. After "삭제" and "확인" the same dialog shows "추가"; add the file and press "업데이트" once. Uploading the same file again worked for all nine tracks of ours.
- After "업데이트", stay on the page until the row reads "처리 중", then about ten seconds more. Leaving after three seconds deleted the old track but did not save the new one (18 rows, uploaded again).
