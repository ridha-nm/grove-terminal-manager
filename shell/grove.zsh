# Grove shell integration for zsh.
# Source from ~/.zshrc:  source "$HOME/.grove/grove.zsh"
# Reports each command's start/finish to the Grove menu bar app. No output is captured.

export GROVE_TTY="$(tty 2>/dev/null | sed 's|^/dev/||')"
_grove_bin="${GROVE_BIN:-$HOME/.grove/bin/grove-status}"

_grove_preexec() {
  [[ -x "$_grove_bin" ]] || return
  "$_grove_bin" shell start --cmd "$1" --cwd "$PWD" --tty "$GROVE_TTY" >/dev/null 2>&1
}

_grove_precmd() {
  local code=$?
  [[ -x "$_grove_bin" ]] || return
  "$_grove_bin" shell end --code "$code" --cwd "$PWD" --tty "$GROVE_TTY" >/dev/null 2>&1
}

_grove_zshexit() {
  [[ -x "$_grove_bin" ]] && "$_grove_bin" shell exit --tty "$GROVE_TTY" >/dev/null 2>&1
}

autoload -Uz add-zsh-hook
add-zsh-hook preexec _grove_preexec
add-zsh-hook precmd _grove_precmd
add-zsh-hook zshexit _grove_zshexit
