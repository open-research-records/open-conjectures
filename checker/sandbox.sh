#!/usr/bin/env bash
# Run a command on submitted Lean code inside a bubblewrap sandbox:
#   - no network (a fresh, empty network namespace), no view of other processes (pid namespace);
#   - a minimal file system: /usr (system libraries, git), the Lean toolchain and the tools
#     directory read-only, the project read-only except its .lake directory, a private /tmp;
#     nothing else of the runner (no home directory, no runner credentials or logs), and the
#     sandbox's own root is remounted read-only;
#   - an empty environment except PATH, HOME=/tmp and LEAN_ABORT_ON_PANIC=1;
#   - a wall-clock limit (SANDBOX_TIMEOUT seconds, default 1200).
#
#   checker/sandbox.sh <project-dir> <command> [args...]
#
# Needs LEAN_ROOT (the toolchain directory); TOOLS_DIR (comparator, lean4export, landrun) is
# optional. Paths keep their host names inside the sandbox, so lake's traces stay valid.
set -euo pipefail

project=$(realpath "$1"); shift
lean_root=$(realpath "${LEAN_ROOT:?LEAN_ROOT is not set}")
limit=${SANDBOX_TIMEOUT:-1200}

args=(
  --unshare-all --die-with-parent --new-session --clearenv
  --ro-bind /usr /usr
  --symlink usr/bin /bin --symlink usr/sbin /sbin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --ro-bind /etc/ld.so.cache /etc/ld.so.cache
  --ro-bind-try /etc/alternatives /etc/alternatives
  --proc /proc --dev /dev --tmpfs /tmp
  --ro-bind "$lean_root" "$lean_root"
  --ro-bind "$project" "$project"
  --bind "$project/.lake" "$project/.lake"
  --chdir "$project"
  --setenv HOME /tmp
  --setenv LEAN_ABORT_ON_PANIC 1
)
path="$lean_root/bin:/usr/bin:/bin"
if [ -n "${TOOLS_DIR:-}" ]; then
  tools=$(realpath "$TOOLS_DIR")
  args+=(--ro-bind "$tools" "$tools")
  path="$tools:$path"
  args+=(--setenv COMPARATOR_LANDRUN "$tools/landrun" --setenv COMPARATOR_LEAN4EXPORT "$tools/lean4export")
fi
args+=(--setenv PATH "$path" --remount-ro /)

exec timeout --kill-after=30 "$limit" bwrap "${args[@]}" -- "$@"
