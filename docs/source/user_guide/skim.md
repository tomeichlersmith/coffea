# How to skim for specific events and columns

In many (most?) high-energy particle physics experiments, there is a natural tension between
keeping all of the information that is collected (so that it is available for some analysis that
has not been imagined yet) and decreasing the amount of data stored to make it easier and faster
to do the analysis.

Since only **you** the analyzer know what data **you** need, you will likely end up in a position
where the data samples available to you are carrying around a lot of extra information that is
not necessary for your analysis. This extra data -- even if its not being copied into memory --
slows down your analysis code.

One of the simplest and best-performing strategies to get around this performance bottleneck
is to filter out events and columns that you will "never" use. "Never" is the key word here and
is the reason it falls to you: different analyses require different events and columns of data,
so a single data schema cannot cover all of the different possible analyses and be performant.
(And, for the CMS case, the NanoAOD format is already a "slimmed-down" version of the full data
collected by the detector.)

Which events and columns you choose to drop from your files is up to you and your knowledge
of the analysis you are doing. Below is an example where we are trying to reconstruct a mass
using pairs of muons, so the events and columns being dropped are the ones that are unrelated
to that calculation.

Use boolean selection to keep only certain events (e.g. `events[ak.num(dimuons)>0]`)
Just boolean selection led to a 3-fold decrease in file size (367MB to 109MB).

Use `ak.without_field` to drop certain fields/columns (e.g. `ak.without_field(events, 'Jets')`).
Use `ak.materialize` (if needed) and the `.nbytes` member to check on size of specific fields.

```
slim = events[ak.num(dimuons)>0]
for f in ["L1","HLT"]:
    slim = ak.without_field(slim, f)
```

Initial skim took a long time with all the write operations, with an iterative executor it took almost 10hr,
but the data size was significantly reduced: from a sample size of ~80GB to one less than 9GB.

- Analysis on the skimmed fileset (but not re-partitioned/merged) took less than 2min.
- Analysis on the skimmed and re-partitioned fileset took less than 40s
