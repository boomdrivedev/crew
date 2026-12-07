# shellcheck shell=sh
# Pending You's wake mod on each login's CLAUDE_CODE_PLUGIN_DIRS (Boom:
# a-host-that-runs-crew-takes-the-boomdrive-crew-flake), Boomdrive
# v0.49.2's nix/modules/plugin-dirs.sh, unchanged (its record 0044, point
# 5): boomdrive-crew's companions' modules put these lines in
# `environment.extraInit` where Pending You is installed, so every login
# shell runs them, the one Flume reads each agent's environment from among
# them. For a user whose folder holds the mod, they put it ahead of the
# paths already there, once, and export the variable; for a user with
# none, they leave the environment as it is.
if [ -d "$HOME/.config/pendingyou/mod" ]; then
  case ":${CLAUDE_CODE_PLUGIN_DIRS-}:" in
  *":$HOME/.config/pendingyou/mod:"*) ;;
  *)
    CLAUDE_CODE_PLUGIN_DIRS="$HOME/.config/pendingyou/mod${CLAUDE_CODE_PLUGIN_DIRS:+:$CLAUDE_CODE_PLUGIN_DIRS}"
    export CLAUDE_CODE_PLUGIN_DIRS
    ;;
  esac
fi
