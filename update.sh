#!/bin/zsh
# Update Grove: pull latest code and reinstall.
set -euo pipefail
cd "${0:A:h}"
if [[ ! -d .git ]]; then
  echo "Not a git checkout. Clone the repo first, then run this from inside it."
  exit 1
fi
git pull --ff-only
./install.sh
echo "Updated."
