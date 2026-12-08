# vLLM Korean Documentation

An independent repository for selected Korean translations of the [official vLLM documentation](https://docs.vllm.ai/en/stable/).

## Upstream build

The Markdown source lives in [`vllm-project/vllm` under `docs/`](https://github.com/vllm-project/vllm/tree/main/docs). Read the Docs installs the dependencies from [`requirements/docs.txt`](https://github.com/vllm-project/vllm/blob/main/requirements/docs.txt) and builds the site with MkDocs and the Material theme. [`mkdocs.yaml`](https://github.com/vllm-project/vllm/blob/main/mkdocs.yaml) configures navigation and generators that pull content from `examples/` and `vllm/`, including code examples, CLI arguments, and API references. The hosting and build steps are in [`.readthedocs.yaml`](https://github.com/vllm-project/vllm/blob/main/.readthedocs.yaml).

On 2026-12-08, `docs.vllm.ai/` redirected to `/en/latest/` and the response identified the `vllm` Read the Docs project. The separate [`vllm-project/vllm-docs`](https://github.com/vllm-project/vllm-docs) renderer uses Next.js and reads the same source Markdown from a submodule.

This repository builds its own Markdown with MkDocs and Material. It needs only the documentation dependencies and links to the official site for generated references.

## Upstream sync

The [sync workflow](.github/workflows/sync-upstream.yml) runs daily at 12:17 KST and can be run manually from the repository's default branch. It checks out the full file tree at the tip of `vllm-project/vllm:main` with depth 1 and mirrors the tracked Markdown under [`upstream/docs/`](upstream/docs/). [`upstream/REVISION`](upstream/REVISION) records the upstream commit that last changed the mirror. Code examples outside `docs/`, binary assets, and pages generated at build time can be consulted in the upstream checkout or on the official site.

Each run updates added, changed, and removed Markdown and regenerates the [translation status](upstream/STATUS.md). The GitHub Actions summary shows the files changed in that run. The workflow commits only `upstream/` to the default branch using `GITHUB_TOKEN`. It requires GitHub Actions to be enabled and repository rules to allow the bot's fast-forward push. Korean translations stay in `docs/`, including translations whose sources have been removed.

To run the same sync locally from the translation repository, pass the path to a vLLM checkout. The script reads the checkout's committed `HEAD`.

```sh
python3 scripts/sync_upstream.py /path/to/vllm-checkout
```

## Local preview and build

Use Python 3.11 or newer.

```sh
python3 -m venv --copies .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdocs build --strict
mkdocs serve
```

Open <http://127.0.0.1:8000/> for the preview. The build writes static files to `site/` and fails on warnings, including broken local Markdown links and heading anchors.

## GitHub Pages

The [Pages workflow](.github/workflows/pages.yml) runs the same strict MkDocs build for changes to the site. Select **Settings → Pages → Source → GitHub Actions**, then run **Build and deploy documentation** from the Actions tab to publish the first build after enabling Pages. The workflow reads the configured Pages URL for each build, including a configured custom domain. The site uses relative links and can also be served at the default `/vllm-docs-kr/` project path.

## Add a translation

1. Pick a published page and find its source in `upstream/docs/`. For [Quickstart](https://docs.vllm.ai/en/latest/getting_started/quickstart/), use `upstream/docs/getting_started/quickstart.md` and record the commit from `upstream/REVISION`. To translate a particular release, use that release's source commit and published URLs.
2. Put the Korean Markdown under the same relative path in `docs/`. To translate the upstream `docs/README.md` as the home page, use `docs/index.md`. Identify the page as a Korean translation and link both the official page and the immutable GitHub source. Keep upstream copyright and attribution notices. Preserve commands, identifiers, code examples, and heading anchors that links depend on. Use explicit IDs such as `{#offline-batched-inference}` where heading translation changes the anchor.
3. Use relative Markdown links for pages already translated here. Use published English URLs, preferably for the corresponding version, for other pages and generated references. Resolve source-only links such as `[LLM][vllm.LLM]` to official API URLs and links to example files to GitHub URLs at the same commit. For figures, retain required notices and keep permitted copies under `docs/assets/`. Review any includes or diagrams against the rendered English page when adding them.
4. Record the exact English source blob in an HTML comment, `<!-- upstream-blob: SHA -->`. For the mirrored Quickstart, get the SHA with `git hash-object --no-filters upstream/docs/getting_started/quickstart.md`. For a different source revision, get it with `git -C /path/to/vllm-checkout rev-parse COMMIT:docs/getting_started/quickstart.md`. The status report compares this blob with the current mirror, so an older release may need review. Update the marker and source link after reviewing the upstream changes.
5. Link the translated page from `docs/index.md`. Run `mkdocs build --strict` and preview the result, including links, code tabs, and notes.

Upstream material and translations are distributed under the [Apache License 2.0](LICENSE).
