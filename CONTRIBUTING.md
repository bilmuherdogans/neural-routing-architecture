# Contributing to NRA

Thank you for your interest. NRA is a research prototype; the most valuable contributions are **criticism, independent reproduction and tests on new data**.

*Türkçe özet: Eleştiri, bağımsız yeniden üretim ve kendi verinizle denemeler en değerli katkılardır. Ayrıntılar için wikideki [Yol Haritası ve Katkı](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Yol-Haritasi-ve-Katki) sayfasına bakın.*

## Ways to help

1. **Reproduce a result.** Pick a number from the [Results](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Results-and-Evaluation) page, re-run it ([how](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments)) and open an issue with what you got — agreement or not.
2. **Find a flaw.** Bugs, measurement traps, unfair baselines, invariant violations: please open an issue with a minimal example.
3. **Point to related work.** A systematic literature review has not been done yet; references to prior work that does the same thing are welcome.
4. **Try your own data.** Especially non-image data or real camera sessions with many objects and several users.

## Ground rules for code changes

- Run `python -m pytest tests` (and the demo tests in `apps/webcam-demo/`) before opening a pull request; add tests for new behaviour.
- The invariants (INV-1 … INV-15) must keep holding; the frozen v0.1.0 specification is not changed by pull requests. Proposed behaviour changes go through an issue first and, if accepted, into the next specification draft.
- New extensions are added **off by default** so that the default configuration keeps reproducing v0.1.0 results.
- Do not use test seeds for tuning (development and test seeds are listed in the protocol).
- Never commit camera images, recordings, memory states or model weights.

## License of contributions

By contributing you agree that your contribution is licensed under the project's licenses: PolyForm Noncommercial 1.0.0 for code and CC BY-NC-SA 4.0 for documentation.

## Conduct

Be respectful and specific. Criticise ideas and measurements, not people.
