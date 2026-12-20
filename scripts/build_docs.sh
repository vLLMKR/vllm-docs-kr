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

# Keep upstream hooks and exclusions. A shallow checkout cannot supply revision dates.
awk '
  /^  - git-revision-date-localized *$/ { next }
  { print }
  /^hooks:/ { print "  - korean_site.py" }
  /^exclude_docs:/ { print "  mkdocs/overrides/\n  mkdocs/hooks/\n  mkdocs/gen_files/" }
' "$checkout/mkdocs.yaml" > "$checkout/vllm-upstream.yaml"
cp "$project_root/mkdocs.overlay.yaml" "$checkout/vllm-kr.yaml"
cp -R "$project_root/overrides" "$checkout/vllm-kr-overrides"
cp "$project_root/scripts/korean_site.py" "$checkout/"
python3 "$project_root/scripts/sync_upstream.py" --stage "$checkout" | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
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
