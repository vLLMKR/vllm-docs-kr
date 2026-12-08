#!/usr/bin/env bash
set -euo pipefail

mode=${1:-build}
case "$mode" in
  build|serve) ;;
  *) printf 'Usage: bash scripts/build_docs.sh [build|serve]\n' >&2; exit 2 ;;
esac
if [[ $# -gt 0 ]]; then
  shift
fi

project_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
read -r revision < "$project_root/upstream/REVISION"
if [[ ! "$revision" =~ ^[0-9a-f]{40}$ ]]; then
  printf 'Invalid upstream revision: %s\n' "$revision" >&2
  exit 1
fi

checkout=$(mktemp -d /tmp/vllm-kr-build.XXXXXX)
trap 'rm -rf -- "$checkout"' EXIT
git -C "$checkout" init --quiet
git -C "$checkout" fetch --depth 1 --no-tags https://github.com/vllm-project/vllm.git "$revision"
git -C "$checkout" checkout --quiet --detach FETCH_HEAD

# A shallow snapshot cannot supply trustworthy per-page Git revision dates.
awk '$0 != "  - git-revision-date-localized"' "$checkout/mkdocs.yaml" > "$checkout/vllm-upstream.yaml"
cp "$project_root/mkdocs.overlay.yaml" "$checkout/vllm-kr.yaml"
cp -R "$project_root/overrides" "$checkout/vllm-kr-overrides"
cp -R "$project_root/docs/." "$checkout/docs/"
cp "$project_root/LICENSE" "$checkout/docs/LICENSE"

python3 -m venv --copies "$checkout/.venv"
"$checkout/.venv/bin/python" -m pip --disable-pip-version-check install --quiet --no-cache-dir --require-hashes \
  -r "$checkout/requirements/docs.txt"

cd -- "$checkout"
export READTHEDOCS_GIT_IDENTIFIER="$revision"
export XDG_CACHE_HOME="$checkout/.cache"
if [[ "$mode" == build ]]; then
  set -- --site-dir "$project_root/site" "$@"
fi
"$checkout/.venv/bin/mkdocs" "$mode" --config-file vllm-kr.yaml --strict \
  "$@"
