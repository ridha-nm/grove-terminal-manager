#!/bin/zsh
# Claude Code hook bridge for Grove. Reads the hook JSON on stdin.
# Registered for SessionStart, UserPromptSubmit, PreToolUse, PostToolUse,
# PermissionRequest, Notification, Stop, SessionEnd.
_grove_bin="${GROVE_BIN:-$HOME/.grove/bin/grove-status}"
[[ -x "$_grove_bin" ]] || exit 0
exec "$_grove_bin" hook "$1"
