# Contributing to ScopeTrace

Thank you for your interest. ScopeTrace is an **individual assessed final-year project** at the University of Westminster, so the rules below depend on timing.

| Period | What is welcome |
| --- | --- |
| **Until submission (April 2027)** | Issues: bug reports, questions, suggestions, dataset or literature pointers. Code pull requests cannot be merged, because the assessed work must be the author's own. |
| **After submission** | Issues and pull requests, following the steps below. |

## Ground rules

- **No patient data, ever.** Do not upload images, videos, reports or any information that could identify a person, in issues, pull requests or commits.
- **Respect dataset licences.** REAL-Colon and HyperKvasir are CC BY 4.0: credit their authors.
- **Not a medical device.** Do not describe ScopeTrace as diagnostic or clinically validated.
- Be respectful and constructive. Harassment of any kind is not tolerated.

## Reporting an issue

1. Search existing issues first.
2. Open a new issue and choose **Bug report** or **Feature request**.
3. For bugs, include: the notebook and cell, the full error message, Colab or local, and what you expected.

## Contributing code (after April 2027)

1. **Fork** the repository and create a branch from `main`:
   `git checkout -b fix/short-description` or `feature/short-description`
2. **Set up** following [docs/INSTALLATION.md](docs/INSTALLATION.md).
3. **Make your change**, following the style rules below.
4. **Test**: run `pytest` and re-run any notebook you changed from top to bottom.
5. **Commit** with a clear message: `fix: crop offset when border is asymmetric`.
6. **Open a pull request** explaining what changed, why, and how you tested it.

## Style

- Python 3.11, formatted with **black** and checked with **ruff**.
- Functions get a short docstring; names describe what things are (`frame_index`, not `fi`).
- Reusable code goes in `src/`; notebooks call it rather than copying it.
- Notebooks: clear all outputs before committing, keep cells in run order, and save anything heavy to Drive, not the repository.
- Never commit `data/`, `outputs/`, model weights or credentials.

## Questions

Open an issue labelled **question**.
