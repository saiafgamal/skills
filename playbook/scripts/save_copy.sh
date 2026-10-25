#!/bin/bash
# Copy a playbook into the collection folder and verify both copies match.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: save_copy.sh /absolute/path/to/playbook-name.md /path/to/collection-folder" >&2
  exit 64
fi

source_file="$1"
destination_dir="${2/#\~/$HOME}"

if [[ ! -f "$source_file" ]]; then
  echo "PLAYBOOK_COPY_FAILED: source file does not exist: $source_file" >&2
  exit 66
fi

case "$source_file" in
  *.md) ;;
  *)
    echo "PLAYBOOK_COPY_FAILED: source must be a Markdown file: $source_file" >&2
    exit 65
    ;;
esac

base_name="$(basename "$source_file")"
source_real="$(cd "$(dirname "$source_file")" && pwd -P)/$base_name"

mkdir -p "$destination_dir"
destination_real="$(cd "$destination_dir" && pwd -P)/$base_name"

if [[ "$source_real" == "$destination_real" ]]; then
  echo "PLAYBOOK_COPY_SKIPPED: project folder is the collection folder"
  exit 0
fi

cp -p "$source_real" "$destination_real"

if ! cmp -s "$source_real" "$destination_real"; then
  echo "PLAYBOOK_COPY_FAILED: copies are not identical" >&2
  echo "SOURCE: $source_real" >&2
  echo "COPY:   $destination_real" >&2
  exit 68
fi

echo "PLAYBOOK_COPY_VERIFIED"
echo "SOURCE: $source_real"
echo "COPY:   $destination_real"
echo "SHA256: $(shasum -a 256 "$source_real" | awk '{print $1}')"
