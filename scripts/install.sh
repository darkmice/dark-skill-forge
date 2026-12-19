#!/usr/bin/env bash
# Safe symlink installer / verifier / uninstaller for Dark Skill Forge.
# Usage:
#   bash scripts/install.sh [--target DIR] [--skills s1,s2] [--dry-run] [--verify] [--uninstall]

set -euo pipefail

REPO_DIR=$(cd "$(dirname "$0")/.." && pwd)
TARGET_DIR="${HOME}/.agents/skills"
SKILLS_ARG=""
DRY_RUN=0
MODE="install"

usage() {
  cat <<'EOF'
Usage: bash scripts/install.sh [OPTIONS]

Options:
  --target DIR       Target skills directory (default: ~/.agents/skills)
  --skills LIST      Comma-separated skill names (default: all skills in repo)
  --dry-run          Preview actions without modifying the filesystem
  --verify           Verify installed symlinks and SKILL.md readability
  --uninstall        Remove only symlinks pointing into this repository
  -h, --help         Show this help message
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      [ $# -ge 2 ] || { echo "missing value for --target" >&2; exit 1; }
      TARGET_DIR=$2
      shift 2
      ;;
    --skills)
      [ $# -ge 2 ] || { echo "missing value for --skills" >&2; exit 1; }
      SKILLS_ARG=$2
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --verify)
      MODE="verify"
      shift
      ;;
    --uninstall)
      MODE="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

# Expand leading tilde if passed literally
case "$TARGET_DIR" in
  "~") TARGET_DIR="$HOME" ;;
  "~/"*) TARGET_DIR="$HOME/${TARGET_DIR#~/}" ;;
esac

# Discover available skills in repo
ALL_SKILLS=()
for d in "$REPO_DIR"/*/; do
  [ -d "$d" ] || continue
  name=$(basename "$d")
  case "$name" in
    .*|dist|scripts) continue ;;
  esac
  if [ -f "$d/SKILL.md" ]; then
    ALL_SKILLS+=("$name")
  fi
done

SELECTED=()
if [ -n "$SKILLS_ARG" ]; then
  IFS=',' read -r -a raw_list <<< "$SKILLS_ARG"
  for s in "${raw_list[@]}"; do
    s=${s//[[:space:]]/}
    [ -z "$s" ] && continue
    if [ ! -f "$REPO_DIR/$s/SKILL.md" ]; then
      echo "ERROR: skill not found in repository: $s" >&2
      exit 1
    fi
    SELECTED+=("$s")
  done
else
  SELECTED=("${ALL_SKILLS[@]}")
fi

if [ "${#SELECTED[@]}" -eq 0 ]; then
  echo "ERROR: no skills selected" >&2
  exit 1
fi

if [ "$MODE" = "verify" ]; then
  failed=0
  for s in "${SELECTED[@]}"; do
    dest="$TARGET_DIR/$s"
    src="$REPO_DIR/$s"
    if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ] && [ -f "$dest/SKILL.md" ]; then
      echo "OK       $s -> $src"
    elif [ -L "$dest" ]; then
      echo "MISMATCH $s -> $(readlink "$dest") (expected $src)"
      failed=1
    elif [ -e "$dest" ]; then
      echo "NON-LINK $s exists at $dest (not a symlink)"
      failed=1
    else
      echo "MISSING  $s (not found at $dest)"
      failed=1
    fi
  done
  exit "$failed"
fi

if [ "$MODE" = "uninstall" ]; then
  for s in "${SELECTED[@]}"; do
    dest="$TARGET_DIR/$s"
    src="$REPO_DIR/$s"
    if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
      if [ "$DRY_RUN" -eq 1 ]; then
        echo "DRY-RUN REMOVE $dest -> $src"
      else
        rm "$dest"
        echo "REMOVED  $dest"
      fi
    elif [ -e "$dest" ] || [ -L "$dest" ]; then
      echo "SKIP     $dest (does not point to $src)"
    else
      echo "ABSENT   $dest"
    fi
  done
  exit 0
fi

# Install mode
if [ "$DRY_RUN" -eq 0 ]; then
  mkdir -p "$TARGET_DIR"
fi

conflicts=0
linked=0
already=0

for s in "${SELECTED[@]}"; do
  src="$REPO_DIR/$s"
  dest="$TARGET_DIR/$s"
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "OK       $s (already linked -> $src)"
    already=$((already + 1))
  elif [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "CONFLICT $s ($dest already exists and does not point to $src; skipped)"
    conflicts=$((conflicts + 1))
  else
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "DRY-RUN  ln -s $src $dest"
    else
      ln -s "$src" "$dest"
      echo "LINKED   $s -> $src"
    fi
    linked=$((linked + 1))
  fi
done

echo ""
echo "Summary: target=$TARGET_DIR linked=$linked already_ok=$already conflicts=$conflicts dry_run=$DRY_RUN"
if [ "$conflicts" -gt 0 ]; then
  echo "Resolve conflicts manually before re-running; existing files were left untouched." >&2
  exit 2
fi
