# Updating RaRi

Make changes in the Git working copy. Code edited in another folder on your computer stays there until you copy the intended files into the working copy and push them.

## A routine update

1. Start from an up-to-date main branch. Create a branch such as `feature/search-filters`.
2. Make a focused change. Add tests for the behavior, including an example of a failed request if relevant.
3. If you edit the public sample passages, run `python -m scripts.sync_samples` from the root. Check the questions, captions and README animation still match. The script reads only the bundled example folder.
4. Run the following checks with the MCP environment active.

```bash
python -m unittest discover -s tests -v
python RaRi.py --demo
git status --short
```

5. Stage the intended files by name. Inspect the exact changes, including sample data.

```bash
git diff --cached
git diff --cached --check
python scripts/check_public_files.py
```

6. Commit with a short description of the behavior you changed. Push the branch and open a pull request. Mention how you tested it. Add a changelog entry for user-visible updates.

## Automated maintenance

The [checks workflow](.github/workflows/checks.yml) runs on pushes, pull requests and Monday mornings at 04:17 UTC. It uses Python 3.11 and 3.12. It can also be started manually. [Dependabot](.github/dependabot.yml) checks Python packages and GitHub Actions weekly and proposes updates through pull requests. Review changes and passing checks before merging.

Avoid publishing `.env`, history, private knowledge files, Chroma databases, embeddings or real user conversations. File filters catch common mistakes only. If you expose an API key, revoke it at the provider and replace your local value.

## Showcase

Open `docs/index.html` in a browser. It is self-contained and does not require a development server. To host it on GitHub Pages, use the main branch and the `/docs` directory as the publishing source. Only put public material under `docs`.
