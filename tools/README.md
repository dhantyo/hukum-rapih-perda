# Working files of the page reading

Scripts of the rounds in [docs/reading-pages.md](../docs/reading-pages.md), kept so that a new session can go
on. They are not a maintained tool. Run them from `hukum-rapih/pipeline` with
`PERDA_WORK=<a folder> uv run --with pillow python <this folder>/<script>`.

| File | What |
|---|---|
| `vocab.py` | scores every waiting page again with the words of typed Perda pages (place names); writes `rescored.json`, `voc.json` |
| `mkround2.py <round> <pages>` | the next pages with their pictures: before 2011 first, worst first |
| `ROUND.md`, `SECOND.md` | what an agent is told: read pages; read amounts a second time |
| `nums2.py <round>...` | pages whose numbers need a second reader |
| `second.py`, `recon.py` | enlarged pictures for that reader; keep the amounts two readings agree on |
| `blankcheck.py <round>` | draws pages called blank again with Poppler |
| `big.py`, `BIG.md` | draws the pages of `lists/draw-larger.txt` in enlarged halves; what their reader is told |
| `modern.py` | words a transcript spells the modern way where OCR saw the old spelling; look at the picture before changing one |
| `lists/` | pages to draw larger, pages to read again |
| `held/` | transcripts whose numbers wait for a second reader; not stored in `data/` |
