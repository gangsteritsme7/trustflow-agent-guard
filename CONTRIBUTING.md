# Contributing

1. Check existing issues and pull requests before starting.
2. Fork the repository and create a focused branch.
3. Install locally: `python -m pip install -e .`.
4. Add or update a regression test and run `python -m unittest discover -s tests -v`.
5. Describe the motivation, behavior changes, and tests in your PR. Disclose meaningful AI assistance; confirm you reviewed the changes.
6. Keep changes focused; don't submit duplicate or generated activity solely to inflate metrics.

Good starter tasks: improve documentation examples; add tests for argument schema or invalid provenance; propose a framework adapter with a mocked test and a reproducible integration example.

Never commit API credentials, personal data, or live attack targets.
