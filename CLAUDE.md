# oral-history-transcript-tools

Tools for preparing interview transcripts for an Oral History as Data (OHD) site. See README.md.

- The skills are in `.claude/skills/ohd-*`. Start with `ohd-prep` when someone has transcripts to add.
- Every skill runs `python3 ohd_transcripts.py` from this repo's root. Run `python3 ohd_transcripts.py site` first:
  files go to the site chosen with `--site`, the current folder if it is a site, the site saved with
  `ohd_transcripts.py site PATH`, or `output/` in this repo. That folder is usually outside this repo.
- Keep temporary JSON files (topics, ranges, sections, plans) in `.work/`. It is git-ignored, and so are `output/` and `.ohd-site`.
- Never rewrite the words of a transcript. Change only tags, indexes and row splits, and ask before
  overwriting an existing file.
- Rules are shared between `js/*.js` (browser page) and `ohd_transcripts.py`. `split` and `topicindex` are
  mirrored in Python, so change both sides together.
- Tests: `node test.js` and `python3 test_ohd.py`.
