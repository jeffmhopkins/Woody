# SPI link — consolidation record

**Past tense only, and no live value.** Every live value is in
[`spi-link.md`](spi-link.md), in the pages it was assembled from, or in
`config/figures.yaml`. If a number appeared here it would be in the wrong file.

This directory did not exist before 2026-09-21. Until then the circuit was
described twice — once in `hardware/carrier/carrier.md` §4 and once in
`hardware/module/digital-and-supervision/digital-and-supervision.md` —
and each half derived statements from parts that were drawn only in the other.
The consolidation moved text and did nothing else: no value was edited, no
contradiction between the two halves was reconciled and no open question was
closed.

## 2026-12-21 — the module's half left this page

The module was designed again (ADR 0032, #61). Until then this page carried
the old receiver's pull network, its four link states and the results of this
directory's own simulation suite, which modelled that receiver. Those
sections were removed, not edited, and the suite was retired: the receiving
end is described and simulated once, on `module/spi-receive`. The loop-budget
block was replaced by a citation of the tracked figure. Every version of the
removed text is in git.
