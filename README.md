# vLLM Korean Documentation

[vLLM 한국어 문서](https://docs.vllm.kr/) publishes selected Korean translations of the [latest vLLM documentation](https://docs.vllm.ai/en/latest/). See the [translation status](upstream/STATUS.md) for pages awaiting review.

## Upstream build

The Markdown source lives in [`vllm-project/vllm` under `docs/`](https://github.com/vllm-project/vllm/tree/main/docs). Read the Docs installs the dependencies from [`requirements/docs.txt`](https://github.com/vllm-project/vllm/blob/main/requirements/docs.txt) and builds the site with MkDocs and the Material theme. [`mkdocs.yaml`](https://github.com/vllm-project/vllm/blob/main/mkdocs.yaml) configures navigation and generators that pull content from `examples/` and `vllm/`, including code examples, CLI arguments, and API references. The hosting and build steps are in [`.readthedocs.yaml`](https://github.com/vllm-project/vllm/blob/main/.readthedocs.yaml).

On 2026-12-20, `docs.vllm.ai/` redirected to `/en/latest/` and the response identified the `vllm` Read the Docs project. We follow `main`. A Read the Docs deployment may lag behind the commit pinned here.

The site builds the full upstream documentation at the revision recorded in `upstream/REVISION`, including images, examples, and generated API and CLI references. The shallow checkout omits per-page Git revision dates. [home.md](home.md) is the Korean landing page. The [navigation hook](scripts/korean_site.py) retains the generated sections and pages, translates common labels and removes external menu links. Technical articles retain source and example links. A pre-deployment check rejects upstream promotion on the home page or in the shared navigation.

## Upstream integration

Translations use the same Markdown paths, extensions, generated-content markers and anchors as the main repository. The build compares each translation's `upstream-blob` comment with the Git blob at that path in the pinned checkout. A blob identifies the file contents, so an unrelated commit leaves translations active. The build makes this decision again even when the saved status report is out of date.

| Source or translation change | Published result |
| --- | --- |
| New or untranslated page | English source |
| Matching blob and snippet directives | Korean translation |
| Changed source with a usable reviewed version | Reuse matching Korean blocks in the latest source. New and edited blocks stay in English. Deleted blocks disappear. |
| Missing history, ambiguous marker, mismatched translation structure or no usable matches | Latest pinned English file until reviewed |
| Source deleted or moved | No overlay at the old path. Upstream redirects remain in effect. A new path starts in English. |
| Translation removed | English source |
| Images, examples, generators, or API code changed | Rebuilt from the pinned checkout |

The sync never edits `docs/`. A unique identical blob at a different path is a move candidate. Verify it and move the translation with `git mv` after checking relative links. For moves with edits, inspect `git log --name-status -M -- upstream/docs/`. Includes such as `*.inc.md` are tracked independently, so a translated page may contain a newly updated English section. Changes in other files can still require editorial review.

### Partial translations

The [block matcher](scripts/merge_translation.py) reads the reviewed English file from the history of the same mirror path. Use a full clone of **this repository** for local work. The upstream vLLM checkout can stay shallow. Each build compares against the last human review, even after several upstream updates.

Keep the order and boundaries of paragraphs, headings, list items, tables and code blocks aligned with the reviewed English source. Blocks must match the current English text exactly within their heading, snippet and tab context. Repeated text requires the same occurrence count and identical translations. Front matter, fenced code, tabs and snippet directives come from the latest source during partial publication. For example, an updated Python version in a shell command takes effect without dropping the Korean introduction.

The matcher checks structure and link targets. It cannot establish meaning or detect every reordering of similar paragraphs. Review the full file, especially when the context of an unchanged paragraph has changed. Never advance a marker just to suppress an issue.

### Review queue

The [status report](upstream/STATUS.md) lists pending reviews first, then current translations and the untranslated backlog by directory. Counts cover Markdown files, including shared snippets. P1 covers Getting Started, complete fallback and missing sources. P2 covers other partial translations.

The [issue workflow](.github/workflows/translation-review.yml) runs independently of deployment after successful syncs, relevant pushes to `main`, or manual dispatch. It creates one issue per affected translation, updates the diff as the source changes, closes it when review is complete or the translation is retired, and reopens it if the same path needs review again. Untranslated files stay in the backlog. Only marked issues owned by `github-actions[bot]` are managed. Keep discussion in comments since the bot maintains the title and body.

Preview pending issue text locally with `python3 scripts/review_issues.py`. For a changed file, compare both versions of the English source, update the Korean file and follow the [review steps](#add-a-translation). Check that the file returns to **Current** before submitting.

## Upstream sync

The [sync workflow](.github/workflows/sync-upstream.yml) runs daily at 12:17 KST and can be run manually from the repository's default branch. Recovery runs at 14:43 and 18:27 KST check for a successful default-branch sync since 12:17 KST, including manual runs. If none is confirmed or the run history is unavailable, they retry the sync. Otherwise they skip the snapshot and push steps. The Actions summary links the previous success or records the recovery attempt. Manual runs always sync. An independent [Cloudflare Worker](sync-recovery/) checks GitHub at 06:30 KST on the 1st, 5th, 10th, 15th, 20th, 25th and 30th of each month (no 30th in February). One UTC trigger runs at 21:30 on days 4, 9, 14, 19, 24 and 28 through 31. The Worker checks the Korean date and immediately exits on extra month-end dates without contacting GitHub. It checks the latest ten sync runs on `main` since the previous day's 12:17 KST slot. If none succeeded and none are active, it dispatches the existing workflow once. Failed API reads raise an error without dispatching. GitHub must still be able to run the workflow. Check Worker invocation errors and GitHub Actions if the mirror stops advancing.

The sync checks out the full file tree at the tip of `vllm-project/vllm:main` with depth 1 and mirrors the tracked Markdown under [`upstream/docs/`](upstream/docs/). [`upstream/REVISION`](upstream/REVISION) records the upstream commit used by the site. It advances even when the Markdown is unchanged, so the build picks up changes to generated references and assets.

Each run mirrors added, changed and removed Markdown and refreshes the report. The Actions summary shows translation decisions and changed paths. The workflow commits only `upstream/` using `GITHUB_TOKEN`. The Pages workflow listens for a successful sync that advances the default branch. A failed build leaves the previous deployment online. Check the build log and rerun Pages after fixing the cause.

To run the same sync locally from the translation repository, pass the path to a vLLM checkout. The script reads the checkout's committed `HEAD`.

```sh
python3 scripts/sync_upstream.py /path/to/vllm-checkout
```

### Cloudflare recovery Worker

The Worker has no public route, preview URL or storage. Use a fine-grained token scoped to `vLLMKR/vllm-docs-kr` with Actions read and write. Store it as the `SYNC_TOKEN` secret and rotate it before expiry. Never commit the token. For the first deployment, provide a private file containing `SYNC_TOKEN=<value>` with `--secrets-file` and remove it after upload. Later deployments keep the existing secret. GitHub Pages deployment does not update this Worker.

```sh
cd sync-recovery
npm ci
npm test
npm run typecheck
npm run deploy -- --dry-run
npm run deploy
```

## Local preview and build

Use Python 3.11 or newer. The script fetches the pinned upstream checkout into a temporary directory, installs its locked documentation dependencies, and runs MkDocs without installing the vLLM runtime.

```sh
python3 -m unittest discover -s tests -v
bash scripts/build_docs.sh
python3 scripts/rewrite_doc_links.py
python3 scripts/rewrite_doc_links.py --check
python3 scripts/check_site.py
bash scripts/build_docs.sh serve
```

Open <http://127.0.0.1:8000/> for the preview. Restart the preview after editing files in `docs/` to stage the changes. The strict build writes static files to `site/` and fails on MkDocs warnings.

## GitHub Pages

The [Pages workflow](.github/workflows/pages.yml) runs tests, a strict build and a rendered HTML check before deployment. For the production repository, it requires GitHub Pages to use GitHub Actions and `https://docs.vllm.kr/` so that canonical links and the sitemap use the correct domain. After deployment it compares the SHA-256 digest of the live home page with the built file. Compare the deployed `<meta name="vllm-revision">` with [upstream/REVISION](upstream/REVISION) to verify the source snapshot.

After a repository transfer, check the new owner's Pages eligibility, set the custom domain to `docs.vllm.kr`, and point the DNS-only `docs` CNAME at the owner's Pages hostname (currently `vllmkr.github.io`). Confirm HTTPS is enforced. Rerun the entire workflow to rebuild with the restored domain.

After MkDocs generates the site, [the link rewrite](scripts/rewrite_doc_links.py) changes `docs.vllm.ai` hyperlinks to `https://docs.vllm.kr/` when the destination page and any requested anchor exist. It handles `/en/latest/`, `/en/stable/`, legacy HTML paths, and the old LLM and sampling parameter references. Links to separate projects such as TPU and Ascend stay external when those pages are absent. The check fails if a convertible link remains or a local destination is missing. This publication step leaves Markdown, code examples and the live preview unchanged.

## Add a translation

1. Pick a page under `upstream/docs/` and put its Korean translation at the same relative path in `docs/`. See [Quickstart](docs/getting_started/quickstart.md) for an example. Edit the Korean landing page separately in `home.md`.
2. Preserve attribution, commands, examples, links, cross-references such as `[LLM][vllm.LLM]`, and all `--8<--` directives in order. Use explicit heading IDs such as `{#offline-batched-inference}`. Place extra figures under `docs/assets/kr/` with unique names. Upstream assets win collisions.
3. Add exactly one standalone `<!-- upstream-blob: SHA -->` comment after the front matter. Get the 40-character SHA with `git hash-object --no-filters upstream/docs/getting_started/quickstart.md` for Quickstart.
4. For a review, run `git diff <reviewed-blob> <upstream-blob>` using the IDs in the report and a checkout with the mirror history. If an old blob is unavailable, compare the complete current source. Update the translation before replacing the marker. A matching marker records a human review and cannot establish translation quality.
5. Run `python3 scripts/sync_upstream.py --status` to update the report without fetching upstream. Check for `Current`, preview the rendered page and commit the translation with `upstream/STATUS.md`.

Upstream material and translations are distributed under the [Apache License 2.0](LICENSE).
