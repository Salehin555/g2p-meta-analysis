# Recovery brief — values that are only in figures or supplements

Goal: add paired accuracy values (method r and baseline r on the same split) for papers whose comparisons were left as
`figure_only` / `supplement_only` placeholders. Follow the coding rules of `extraction/_EXTRACTOR_BRIEF.md` exactly
(same CSV header, same codes). Read that brief first.

## For each assigned paper
1. Read its card in `notes/B??_cards.md` and its existing rows in `extraction/B??_effects.csv` (the placeholder rows tell
   you which figure / supplementary table holds the values). PDFs: `../PDFs/` (file name is the first line of `text/P###.txt`).
2. **Figures** — render the relevant pages with PyMuPDF at 200–300 dpi into YOUR OWN folder
   a private working folder for your batch (create it; never touch other folders there). Look at the images with the Read tool; crop/zoom (render a clip at higher
   dpi) when needed.
   - If numbers are printed on the figure (bar labels, heat-map cells, tables in figures): transcribe them →
     `value_source = figure_labels`.
   - If not printed: estimate from the axis carefully (use gridlines; zoom) → `value_source = figure_digitized`, and put the
     estimated reading precision in `note` (e.g. "±0.01"). Do not digitise boxplots unless the median line is clearly
     readable; then record the median and say so. Skip panels you cannot read reliably.
3. **Supplements** — only if the values are in a supplementary file: you may download open-access supplementary files
   from Zenodo, GitHub, figshare, Dryad, or the publisher (Frontiers, BMC/Springer static-content, MDPI, PLOS, G3/OUP,
   Wiley) with `curl` into a NEW folder `Review_Workspace\data_online\supplements\P###\`. If a site returns a bot check,
   403, or HTML instead of the file, STOP for that file (never try to get around it) and note "supplement not retrievable".
   Parse xlsx/csv/docx/pdf with Python (`python -I`, scripts kept in your scratchpad folder, not in the download folder) →
   `value_source = supplement`.
4. Keep rows ≤ ~250 per paper (average environments when needed, as in the main brief). Extract ALL methods shown, not just
   the best. Never invent numbers; if a value is unreadable leave it out.

## Output
Write `Review_Workspace\extraction\<BATCH>_effects.csv` (same header as the main brief) with the NEW rows only
(do not copy the old placeholders). Save after each paper. If your batch also re-extracts a whole paper (stated in your
prompt), write its full set of rows there and ALSO a `<BATCH>_studies.csv` with that paper's study row.

Return ≤ 10 lines: rows added per paper, and which papers could not be recovered (reason).
