# Getting files in and out

## Receiving the video
Cloud sandbox: many hosts are blocked (Dropbox, Google Drive and WeTransfer were all blocked). The
reliable channel is the GitHub repo attached to the session.
- **≤ 25 MB:** in the repo on github.com, use Add file → Upload files → Commit changes. Then
  `git fetch origin main` and `git show origin/main:FILE > WORK/src.mp4`.
- **> 25 MB (normal for 1080p exports):** use a **release**, which takes up to 2 GB per file.
  Steps for the user: `https://github.com/OWNER/REPO/releases/new` → Choose a tag (e.g. `video1`) →
  Create new tag → drag the file into "Attach binaries" → Publish release. To add a file later, open the
  release and click the pencil → attach → Update release.
  Download it with:
  `curl -s https://api.github.com/repos/OWNER/REPO/releases` (lists asset URLs), then
  `curl -sSL -o WORK/src.mp4 https://github.com/OWNER/REPO/releases/download/TAG/FILE`
- **Check that it is really the new file.** Users often attach the old file by mistake. Compare
  size or `sha1sum` with the previous source, and run `analyze_video.py --reference OLD.mp4` to see
  what changed.
- Remind the user once that a public repo makes everything uploaded there public.
- WhatsApp-forwarded videos are compressed to ~480p. Ask for the original export if quality matters.

## Returning results
- The chat file tool (SendUserFile) accepts ≤ 30 MB per file. Send `preview.mp4` (render.py makes it
  ≤ 28 MB) plus the `.srt` and the final script as a `.txt`.
- Commit the full-quality mp4 (≤ 100 MB) to the session's working branch together with the `.srt` and
  script, push it, and give the user the GitHub link to the file. They download it with the download
  button on that page.
- Never commit secrets. The repo may be public.
- **Always save the text-free video** (standing request from the user, 2026-12-16): once Vmake or LaMa has
  removed the burned-in captions and text, and before any of our labels, captions, end card or voice go on,
  re-encode it under 100 MB (`ffmpeg -c:v libx264 -crf 20-24 -preset slow -an`, keep the source size and
  frame rate) and commit it as `leverans/textfria/norrtvatt_<tag>_textfri.mp4`, e.g.
  `norrtvatt_video69_textfri.mp4`. Mention its link in the final report. It is the starting point for later
  versions (a new voice, another language, a new hook) without paying for text removal again.

## Final report to the user (write it in their language; Swedish example)
Keep it short and concrete:
1. Where the files are: the preview here, the full quality on GitHub (link).
2. What changed compared with last time or the request: voice model, pauses, script changes.
3. Any timing trade-offs: lines moved, extras dropped because they didn't fit, how much faster
   each part runs ("första delen ca 6 % snabbare, erbjudandet i slutet ca 11 %").
4. Warnings: no background music (unless a music file was supplied), other brands visible in the
   footage, burned-in original text that stays.
5. Credits used in ElevenLabs (add up `price.credits` from the status results), plus the flow link.
6. An invitation to point out any caption that's off. You cannot listen, so they are the final check.
