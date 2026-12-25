# hukum-rapih-perda

Plain text of Indonesian regional regulations (Peraturan Daerah), read once from the PDFs that
[idn-dharmasastra-archive](https://github.com/frenicohansen/idn-dharmasastra-archive) copies from
BPK to archive.org. Raw material for [hukum-rapih](https://github.com/dhantyo/hukum-rapih): machine-read,
not yet parsed, and not an official text.

| Path | What |
|---|---|
| `data/sources/text/perda/<tahun>/<id>.txt` | every printed line, each page closed by a line holding a form feed |
| `data/sources/text/perda/<tahun>/<id>.yaml` | source, sha256, how it was read, how good the text looks, and the pages a model read |
| `runs/<name>.txt` | the file ids one run reads |

`tahun` and `id` are the archive's. BPK lists some Qanun and Peraturan Kepala Daerah as Perda; they
keep the archive's id here.

The code is in hukum-rapih (`pipeline/`, `hukum-rapih text-store --jenis perda`); why the texts are
kept apart is its decision 0085. Pushing a list to `runs/` starts `read.yml`, which reads the files in
it that are not stored yet.

Rows are kept as printed: old spelling and the source's typos stay, and an unreadable page is marked
unreadable, never filled in.
