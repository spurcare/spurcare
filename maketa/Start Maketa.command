#!/bin/bash
cd "$(dirname "$0")" || exit 1
# A double click does not load every shell setting, so look in the usual places too.
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
if ! command -v node >/dev/null; then
  echo
  echo "  Maketa needs Node.js, which is free. The download page is opening now."
  echo "  Install it, then open Start Maketa again."
  echo
  open "https://nodejs.org/en/download"
  exit 1
fi
exec node server/launch.js
