#!/usr/bin/env bash
# Open this repo in a VS Code profile that contains only non-AI extensions.
# Run it from a terminal outside VS Code (it reopens the window in the new profile).
#
# The profile is created on first use and VS Code remembers it for this folder.
# To go back, switch profile via the gear icon > Profiles > Default.
set -euo pipefail

PROFILE="AoC (no AI)"
REPO="$(cd "$(dirname "$0")/.." && pwd)"

EXTENSIONS=(
  ms-python.python
  ms-python.vscode-pylance
  ms-python.debugpy
  meta.pyrefly
  charliermarsh.ruff
  uiua-lang.uiua-vscode
  tamasfe.even-better-toml
  mikestead.dotenv
  usernamehw.errorlens
  pkief.material-icon-theme
)

for ext in "${EXTENSIONS[@]}"; do
  code --profile "$PROFILE" --install-extension "$ext" >/dev/null
done

echo "Extensions in profile '$PROFILE':"
code --profile "$PROFILE" --list-extensions | sed 's/^/  /'

if code --profile "$PROFILE" --list-extensions | grep -i -E 'copilot|amazon-q|claude|gitlab|intellicode|codeium|tabnine|continue|cody|supermaven'; then
  echo "WARNING: AI extension found in profile (listed above)" >&2
  exit 1
fi

code --profile "$PROFILE" "$REPO"
