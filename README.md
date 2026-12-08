# vLLM Korean Documentation

An independent repository for selected Korean translations of the [official vLLM documentation](https://docs.vllm.ai/en/stable/).

## Upstream build

The Markdown source lives in [`vllm-project/vllm` under `docs/`](https://github.com/vllm-project/vllm/tree/main/docs). Read the Docs installs the dependencies from [`requirements/docs.txt`](https://github.com/vllm-project/vllm/blob/main/requirements/docs.txt) and builds the site with MkDocs and the Material theme. [`mkdocs.yaml`](https://github.com/vllm-project/vllm/blob/main/mkdocs.yaml) configures navigation and generators that pull content from `examples/` and `vllm/`, including code examples, CLI arguments, and API references. The hosting and build steps are in [`.readthedocs.yaml`](https://github.com/vllm-project/vllm/blob/main/.readthedocs.yaml).

On 2026-12-08, `docs.vllm.ai/` redirected to `/en/latest/` and the response identified the `vllm` Read the Docs project. The separate [`vllm-project/vllm-docs`](https://github.com/vllm-project/vllm-docs) renderer uses Next.js and reads the same source Markdown from a submodule.

The site builds the full upstream documentation at the revision recorded in `upstream/REVISION`, including images, examples, and generated API and CLI references. Files in `docs/` overlay the matching upstream paths before the build. Pages without an overlay appear in English. The shallow checkout omits per-page Git revision dates.

## Upstream integration

Translations use the same Markdown paths, extensions, generated-content markers, and navigation as the main vLLM repository. To test a translation against upstream directly, copy the Markdown and any new assets to their matching paths in an upstream checkout and build it with upstream's documented MkDocs commands. Keep the Korean site theme and publishing workflows here. Upstream would still need to choose how it hosts and navigates between languages. The separate Next.js renderer consumes the main repository's Markdown, so its navigation and Markdown rendering would need a separate check if it becomes the production site.

## Upstream sync

The [sync workflow](.github/workflows/sync-upstream.yml) runs daily at 12:17 KST and can be run manually from the repository's default branch. It checks out the full file tree at the tip of `vllm-project/vllm:main` with depth 1 and mirrors the tracked Markdown under [`upstream/docs/`](upstream/docs/). [`upstream/REVISION`](upstream/REVISION) records the upstream commit used by the site. It advances even when the Markdown is unchanged, so the build picks up changes to generated references and assets.

Each run updates added, changed, and removed Markdown and regenerates the [translation status](upstream/STATUS.md). The GitHub Actions summary shows the files changed in that run. The workflow commits only `upstream/` to the default branch using `GITHUB_TOKEN`. The Pages workflow listens for the sync run to complete and builds the updated default branch if the sync produced a new commit. Korean translations stay in `docs/`, including translations whose sources have been removed.

To run the same sync locally from the translation repository, pass the path to a vLLM checkout. The script reads the checkout's committed `HEAD`.

```sh
python3 scripts/sync_upstream.py /path/to/vllm-checkout
```

## Local preview and build

Use Python 3.11 or newer. The script fetches the pinned upstream checkout into a temporary directory, installs its locked documentation dependencies, and runs MkDocs without installing the vLLM runtime.

```sh
bash scripts/build_docs.sh
bash scripts/build_docs.sh serve
```

Open <http://127.0.0.1:8000/> for the preview. Restart the preview after editing files in `docs/` to stage the changes. The strict build writes static files to `site/` and fails on MkDocs warnings.

## GitHub Pages

The [Pages workflow](.github/workflows/pages.yml) runs the same strict MkDocs build for changes to the site. Select **Settings → Pages → Source → GitHub Actions**, then run **Build and deploy documentation** from the Actions tab to publish the first build after enabling Pages. The workflow reads the configured Pages URL for each build, including a configured custom domain. The site uses relative links and can also be served at the default `/vllm-docs-kr/` project path.

## Add a translation

1. Pick a published page and find its source in `upstream/docs/`. For [Quickstart](https://docs.vllm.ai/en/latest/getting_started/quickstart/), use `upstream/docs/getting_started/quickstart.md` and record the commit from `upstream/REVISION`. To translate a particular release, use that release's source commit and published URLs.
2. Put the Korean Markdown under the same relative path in `docs/`, including `docs/README.md` for the home page. Identify the page as a Korean translation and link both the official page and the immutable GitHub source. Keep upstream copyright and attribution notices. Preserve commands, identifiers, code examples, and heading anchors that links depend on. Use explicit IDs such as `{#offline-batched-inference}` where heading translation changes the anchor.
3. Preserve relative Markdown links, generated content markers, and cross-references such as `[LLM][vllm.LLM]` so the upstream build can resolve them. For additional figures, retain required notices and keep permitted copies under `docs/assets/`. Review includes and diagrams against the rendered English page.
4. Record the exact English source blob in an HTML comment, `<!-- upstream-blob: SHA -->`. For the mirrored Quickstart, get the SHA with `git hash-object --no-filters upstream/docs/getting_started/quickstart.md`. For a different source revision, get it with `git -C /path/to/vllm-checkout rev-parse COMMIT:docs/getting_started/quickstart.md`. The status report compares this blob with the current mirror, so an older release may need review. Update the marker and source link after reviewing the upstream changes.
5. Run `bash scripts/build_docs.sh` and preview the result, including links, code tabs, and notes. The translation is served at the original document path and picked up by the upstream navigation.

Upstream material and translations are distributed under the [Apache License 2.0](LICENSE).
