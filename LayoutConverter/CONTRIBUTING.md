# Contributing

Thanks for considering a contribution to LayoutConverter.

## Before opening a change

- Search existing issues to avoid duplicating a report or proposal.
- For a bug report, include your Windows version, Python version (if running from source), keyboard layout, steps to reproduce, and the relevant log excerpt. Remove personal information before sharing logs.
- For a feature proposal, describe the use case and expected behavior.

## Development

1. Fork the repository and create a feature branch.
2. Make a focused change and add or update tests when conversion behavior changes.
3. Run the tests:

   ```powershell
   python -m unittest discover -s tests -v
   ```

4. Keep user-facing documentation in both `README.md` and `README_FA.md` in sync when appropriate.
5. Open a pull request describing the change and how it was tested.

Please keep the application compatible with supported Windows versions and avoid introducing unnecessary background services or dependencies.
