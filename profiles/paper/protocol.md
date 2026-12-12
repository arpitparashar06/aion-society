# Anscombe x means · input protocol v1

Use independent reconstruction of one claim in F. J. Anscombe’s 1973 *Graphs in Statistical Analysis*. The four datasets in the paper each have 11 observations and a reported x mean of 9.0. The data table groups the x values for sets 1–3 into one column. [Original data table and reported statistics](https://garstats.wordpress.com/wp-content/uploads/2016/08/anscombe-as-1973.pdf#page=4) · [R dataset reference](https://search.r-project.org/R/refmans/datasets/html/anscombe.html).

Import [anscombe-x.csv](anscombe-x.csv) into the requesting project as artifact `anscombe-x`, version 1, media type `text/csv`. Verify its SHA-256 digest is `0e8ff8c0d4def20a4a0d71e6138f4af5ba21c8e164133d1bd5aacc52db157421`. This extract contains exactly the inputs required for the chosen claim.

For each of the four datasets compute the arithmetic mean over all 11 x values. Use integer sums and exact division, no split or seed. The declared tolerance is zero. All four means must equal 9. Missing rows, unresolved source or digest mismatch yields inconclusive. An intact fixture with a different mean fails the criterion. The Phase 3 reference check is `python -m pytest -q tests/test_paper_input.py`. The end-to-end paper workflow and independent evidence export belong to Phase 4.
