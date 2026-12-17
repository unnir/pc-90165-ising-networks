# Research record

The [work log](../log.md) gives the chronology. For the claims, proofs and exact reproduction commands see the [paper](../ising.pdf) and [repository guide](../README.md).

[`codex.jsonl`](codex.jsonl) is a redacted export of 115 research tool calls and their outputs from the Codex session, with UTC timestamps on 17 December 2026. It covers the exploration of PC-90165 from 15:37 through the first exact limit tests at 16:15. It includes the unsuccessful alternatives, intermediate calculations and the construction of the submitted cells. The numbered records continue through the later checks and the work log records the decisions.

The export is limited to this research. It omits private conversation, local paths and identifiers, unrelated activity, system diagnostics and third-party source text. Local process identifiers have been replaced with ordinal numbers. Some outputs were already truncated during capture. Session helpers such as `irun`, `isave`, `itr`, `ipc` and `pollU` ran commands, wrote files, saved numbered records, ran Python and read pending results. The historical commands refer to the layout used at the time. The final reproducibility scripts in the repository root supersede the exploratory code.

| Records | Contents |
|---|---|
| 001–005 | Trimer coverings, effective interactions, symmetric recursion, first disk searches |
| 006–010 | First success at nine, decomposition by triangular separators, alternate layouts and restarts |
| 011–020 | Composition of asymmetric patches, a simple degree-nine family and the size barrier at eleven |
| 021–027 | Cost-aware recombination, reordering tied vertex choices and a 414-site passing degree-eleven graph |
| 028–034 | Independent polynomial calculation, local optimization, reflected branches and the stronger 560-site graph |
| 035–040 | Alternate periodic cells, cross-checks, diagnostic correction and recursive fillings |
| 041–046 | Byte-for-byte reconstruction, uniform bounds, fresh external checks and degree counts |
| 047–049 | Direct spin elimination on the intermediate graphs, phase controls and offline verification |

The trace retains failures. Record 016 shows a local import error corrected in 017. The work allowance in 017 was too small for that vertex order. Records 018 and 034 show successful checks of the same degree-nine graph, with different labels. The isolated downloader in 043 could not verify its TLS chain. The verified download using `curl` and pinned file digests succeeded in 044.
