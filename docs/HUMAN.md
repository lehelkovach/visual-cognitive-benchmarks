# People

## A person takes the test

    vcb human make results/human/NAME          # 26 short films and sheet.csv
    (watch each film once; write same, different or unsure, and how sure, 1 to 5)
    vcb human score results/human/NAME --who NAME

Or on a page: the films one at a time, each played once, three buttons and how sure; at the
end the page gives the answers as three columns of text (`trial, answer, sure`). Save them
to a file and `vcb human score answers.csv --who NAME`. (The page is made from the same
films; it is not in this repository.)

The sheet is scored by the same code as a system's answers, so a person is one more column
in the table, and the gap between a system and a person is read off by kind of trial.
`key.json` in the folder is the answers; do not open it before filling in the sheet.
Folders under `results/human/` are not committed.

## What may be said about people

Only what was measured, on the same stimuli, with the same scoring:

- A system is compared with people **per test and per measure**, never by one number and
  never as a "developmental age". Children of one age differ widely, tests differ in what
  they ask, and a system can be far ahead of an infant on one test and far behind on the
  next.
- A figure from a paper is used only when the stimuli and the scoring here are the paper's
  own (then the source, the sample and the measure are stated beside it), or else it is
  quoted as background and kept out of the tables.
- Records of individual people, above all of children, are never committed and never
  written to a results file. Aggregates only.

## What there is so far

- The child panel of the first suite (`vcb/legacy_v1.py`, `contour`): the children's own
  trial data (Ayzenberg, Sener, Novick and Lourenco, Science Advances) for the same choices
  a system is given. It is kept as it was first run, and it has a fault: the system is
  shown the very answer images, so it measures matching a picture, not knowing a thing.
  Its figures are a diagnostic, not a comparison with children.
- Nobody has yet taken identity under change. Until someone does there is no human column
  for it.
