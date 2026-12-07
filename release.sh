#!/bin/sh
# The newest release of crew on a line and the next (code.10, crew-release). A release follows its own line:
# one cut from main follows crew's newest release, the v<x.y.z> tag highest by version, and one cut from
# maint/crew-<x.y> follows that line's newest, the v<x.y.z> tag highest by version, never another line's. A
# release tag names a release commit cut from a commit of its line, off that line's history, or, for a release
# made before crew's release commits, the line's own commit. A tag of another line can name a later commit
# (v0.41.12, maint/crew-0.41's, on 2026-12-03), so neither git describe nor a tag's date finds the newest
# release. The next version is git-cliff's bump of the line's newest release by the conventional commits since
# it, <newest>..HEAD, with --count-tags naming that release alone, so git-cliff bumps from it and from no tag
# of a later date. A maint line takes patches alone: when git-cliff finds something to release there, the next
# version is the line's next patch, whatever git-cliff's own bump. A version at or below the line's newest
# release is never cut. Before main's first release, git-cliff reads all of main's history and gives
# cliff.toml's initial_tag; a maint line with no release of its own is refused.
#
#   sh release.sh newest <branch>         the line's newest release; nothing before main's first
#   sh release.sh version <branch>        tag=<next>, a line for $GITHUB_OUTPUT, when a release is due
#   sh release.sh notes <branch> <tag>    git-cliff's notes for the release <tag>, over the same commits
#
# notes reads the Boomdrive release the tree's flake.lock locks, the input boomdrive's original ref, with jq, and
# refuses, naming flake.lock and printing no notes, where it is no release tag v<x.y.z>; it sets that release as
# extra.boomdrive in git-cliff's context of the release, and has git-cliff render that context under cliff.toml, so
# the notes stay git-cliff's and end with the Boomdrive release a crew host's runner and set tools run at
# (crew-release).
#
# <branch> is the branch the release is cut from, main or maint/crew-<major>.<minor>. Run from the
# repository's root, with git-cliff on the path for version and notes and jq for notes; git-cliff reads the
# cliff.toml beside this file, and notes reads the flake.lock of the tree it runs in. The release workflow runs it with the branch it runs on (.github/workflows/release.yml), as
# release-preview does with main (devenv.nix), and tests/contract/test_release.py runs it on a scratch history.
set -eu

here=$(dirname "$0")

usage() {
  echo "usage: release.sh newest <branch> | version <branch> | notes <branch> <v<major.minor.patch>>," >&2
  echo "  <branch> main or maint/crew-<major>.<minor>" >&2
  exit 2
}

# line <branch>: the regular expression of the branch's release tags, every v<x.y.z> on main, v<x.y>.<z> on
# maint/crew-<x.y>, and $maint the maint line's x.y, empty on main
line() {
  case $1 in
  main)
    maint=
    tags='v[0-9]+\.[0-9]+\.[0-9]+'
    ;;
  maint/crew-*)
    maint=${1#maint/crew-}
    printf '%s\n' "$maint" | grep -Eqx '[0-9]+\.[0-9]+' || {
      echo "release: $1 names no line maint/crew-<major>.<minor>" >&2
      exit 2
    }
    tags="v$(printf '%s' "$maint" | sed 's/\./\\./')\\.[0-9]+"
    ;;
  *)
    echo "release: no release is cut from $1, only from main or maint/crew-<major>.<minor>" >&2
    exit 2
    ;;
  esac
}

# newest: the line's release tag highest by version
newest() { git tag --list 'v*' --sort=-v:refname | grep -Ex "$tags" | head -n 1; }

# held: the line's newest release, $base, refusing a maint line that has none
held() {
  base=$(newest)
  if [ -n "$maint" ] && [ -z "$base" ]; then
    echo "release: maint/crew-$maint has no release v$maint.<patch> to follow" >&2
    exit 1
  fi
}

# cliff <argument>...: git-cliff with crew's cliff.toml over the commits since the line's newest release,
# $base, counting it as the only release
cliff() {
  if [ -n "$base" ]; then
    git-cliff --offline --config "$here/cliff.toml" \
      --count-tags "^$(printf '%s' "$base" | sed 's/\./\\./g')\$" "$@" "$base..HEAD"
  else
    git-cliff --offline --config "$here/cliff.toml" "$@"
  fi
}

# above <a> <b>: whether release a's version is above release b's
above() {
  awk -v a="${1#v}" -v b="${2#v}" 'BEGIN {
    split(a, x, "."); split(b, y, ".")
    for (i = 1; i <= 3; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 > y[i] + 0)
    exit 1
  }'
}

# patch <release>: the release's next patch
patch() { printf '%s\n' "${1#v}" | awk -F. '{ printf "v%d.%d.%d\n", $1, $2, $3 + 1 }'; }

[ $# -ge 2 ] || usage
case $1 in
newest)
  [ $# -eq 2 ] || usage
  line "$2"
  newest
  ;;
version)
  [ $# -eq 2 ] || usage
  line "$2"
  held
  next=$(cliff --bumped-version)
  printf '%s\n' "$next" | grep -Eqx 'v[0-9]+\.[0-9]+\.[0-9]+' || {
    echo "release: git-cliff gave no version v<major.minor.patch>: $next" >&2
    exit 1
  }
  if [ -z "$base" ]; then
    echo "release: $next is the first release" >&2
  elif ! above "$next" "$base"; then
    echo "release: $next is not above $2's newest release, $base, so no release is cut" >&2
    exit 0
  elif [ -n "$maint" ]; then
    bumped=$next
    next=$(patch "$base")
    if [ "$bumped" = "$next" ]; then
      echo "release: $next follows $2's newest release, $base" >&2
    else
      echo "release: $next follows $2's newest release, $base, as its next patch: a maint line takes patches alone, where git-cliff gave $bumped" >&2
    fi
  else
    echo "release: $next follows $2's newest release, $base" >&2
  fi
  echo "tag=$next"
  ;;
notes)
  [ $# -eq 3 ] || usage
  line "$2"
  printf '%s\n' "$3" | grep -Eqx "$tags" || {
    echo "release: $3 is no release of $2" >&2
    exit 2
  }
  held
  boomdrive=$(jq -r '.nodes.boomdrive.original.ref // empty' flake.lock 2>/dev/null) || boomdrive=
  printf '%s\n' "$boomdrive" | grep -Eqx 'v[0-9]+\.[0-9]+\.[0-9]+' || {
    echo "release: flake.lock locks no Boomdrive release v<major.minor.patch> for the input boomdrive, so the notes cannot name the Boomdrive a crew host runs" >&2
    exit 1
  }
  context=$(cliff --tag "$3" --context)
  context=$(printf '%s\n' "$context" | jq --arg boomdrive "$boomdrive" 'map(.extra = ((.extra // {}) + { boomdrive: $boomdrive }))')
  printf '%s\n' "$context" | git-cliff --offline --config "$here/cliff.toml" --from-context - --strip all
  ;;
*) usage ;;
esac
