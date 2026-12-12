# Publishing checklist (manual steps)

CI (`/root/thonny-streamlit/.github/workflows/publish.yml`) builds and publishes on a published GitHub Release, using PyPI Trusted Publishing (no API token needed). You must do the following once.

## One-time setup

1. **Push this project to the GitHub repo** `mrmatho/thonny-streamlit-runner` `main` branch (done).
   Confirm the `Tests` workflow passes.
2. **Create a GitHub environment** named `pypi`: repo → Settings → Environments → New environment. (Optional: require manual approval.)
3. **Register a Trusted Publisher on PyPI**: https://pypi.org/manage/account/publishing/ → "Add a new pending publisher":
   - PyPI project name: `thonny-streamlit-runner`
   - Owner: `mrmatho`
   - Repository: `thonny-streamlit-runner`
   - Workflow name: `publish.yml`
   - Environment name: `pypi`
   (A "pending" publisher lets the first release create the project.)
4. **Check the name is free** on PyPI (https://pypi.org/project/thonny-streamlit-runner/).
5. Optionally generate `uv.lock` (`uv lock`) and commit it, as in thonny-html-highlight.

## Per release

1. Bump `version` in `/root/thonny-streamlit/pyproject.toml` and commit to `main`.
2. Create a GitHub Release (tag e.g. `v0.1.0`) and publish it. This triggers the workflow.
3. Check the Actions run, then confirm the package on PyPI.

## Thonny package manager discovery

Thonny's "Manage packages" lists PyPI packages. Add the `thonny` and `plugin` keywords/classifiers if you want better discoverability. Put `keywords = ["thonny", "plugin", "streamlit"]` in `[project]`.

## Before first release

- Test the plugin in a real Thonny install (`uv pip install -e .`, with `streamlit` installed in Thonny's interpreter).
- Check that `Ctrl+F5` doesn't conflict with an existing shortcut.
