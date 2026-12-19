#!/usr/bin/env bash
# usage: run.sh <eval-dir> [set]
# env:
#   REPS=2                 trials per (arm, task)
#   JOBS=4                 parallel workers
#   GEN_RUNNER=claude      generator CLI: claude | codex | grok | agy
#   GEN_MODEL=             optional explicit model for generator (uses CLI default if empty)
#   ARMS="control v2"      optional subset of arms under <eval-dir>/variants/*.md
#
# Runs every arm on every non-empty task in <set>.txt (default: tasks) in an isolated empty
# directory, then has every judge in judges.txt score every output.
# Finished cells are skipped; failed generations and judge replies are left missing so reruns retry them.
#
# Adapted from sorrycc/skills eval-skill (MIT License) for Dark Skill Forge.

set -euo pipefail

S=$(cd "$(dirname "$0")" && pwd)/run.sh

get_task_line() {
  local file=$1 idx=$2
  awk -v n="$idx" 'NF { c++; if (c == n) { print; exit } }' "$file"
}

sanitize_judge_id() {
  printf '%s' "$1" | tr ':/' '__'
}

extract_plain_output() {
  python3 -I -c 'import re, sys
raw, txt, tok, tag = sys.argv[1:]
try:
    with open(raw, encoding="utf-8") as fh:
        s = fh.read()
    assert s.strip()
except Exception:
    sys.exit(1)
m = re.findall(rf"<{re.escape(tag)}>(.*?)</{re.escape(tag)}>", s, re.S) if tag else []
chosen = (m[-1] if m else s).strip()
with open(tok, "w", encoding="utf-8") as fh:
    fh.write("0")
with open(txt, "w", encoding="utf-8") as fh:
    fh.write(chosen + "\n")' "$1" "$2" "$3" "$4"
}

run_gen_cli() {
  local runner=$1 model=$2 empty_dir=$3 msg=$4 out=$5 tag=$6
  case "$runner" in
    claude)
      local args=(-p --setting-sources "" --tools "" --no-session-persistence --output-format json --system-prompt "You are a coding assistant.")
      [ -n "$model" ] && args+=(--model "$model")
      printf '%s' "$msg" | (cd "$empty_dir" && claude "${args[@]}") > "$out.json" 2> "$out.err" || return 1
      python3 -I -c 'import json, re, sys
raw, txt, tok, tag = sys.argv[1:]
try:
    with open(raw, encoding="utf-8") as fh:
        d = json.load(fh)
    assert not d.get("is_error")
    s = d["result"]
except Exception:
    sys.exit(1)
m = re.findall(rf"<{re.escape(tag)}>(.*?)</{re.escape(tag)}>", s, re.S) if tag else []
with open(tok, "w", encoding="utf-8") as fh:
    fh.write(str(d.get("usage", {}).get("output_tokens", 0)))
with open(txt, "w", encoding="utf-8") as fh:
    fh.write((m[-1] if m else s).strip() + "\n")' "$out.json" "$out.txt" "$out.tok" "$tag"
      ;;
    codex)
      local args=(exec --skip-git-repo-check --ephemeral -s read-only -C "$empty_dir" -o "$out.raw")
      [ -n "$model" ] && args+=(-m "$model")
      codex "${args[@]}" "$msg" </dev/null >/dev/null 2>"$out.err" || return 1
      extract_plain_output "$out.raw" "$out.txt" "$out.tok" "$tag"
      ;;
    grok)
      local args=(-p "$msg" --sandbox read-only --permission-mode dontAsk)
      [ -n "$model" ] && args+=(--model "$model")
      (cd "$empty_dir" && grok "${args[@]}") </dev/null > "$out.raw" 2> "$out.err" || return 1
      extract_plain_output "$out.raw" "$out.txt" "$out.tok" "$tag"
      ;;
    agy)
      local iso_msg="Environment constraint: No workspace files, external tools, or subagents are available in this session. Do not call any tools or spawn subagents. Reply directly in a single turn using only the provided text."$'\n\n'"$msg"
      local args=(--dangerously-skip-permissions --disable-slash-commands --output-format json -p "$iso_msg" --print-timeout 5m)
      [ -n "$model" ] && args+=(--model "$model")
      (cd "$empty_dir" && agy "${args[@]}") </dev/null > "$out.json" 2> "$out.err" || return 1
      python3 -I -c 'import json, re, sys
raw, txt, tok, tag = sys.argv[1:]
try:
    with open(raw, encoding="utf-8") as fh:
        d = json.load(fh)
    assert str(d.get("status", "")).upper() != "ERROR" and not d.get("error")
    s = d.get("response") or d.get("result") or ""
    assert s.strip()
except Exception:
    sys.exit(1)
m = re.findall(rf"<{re.escape(tag)}>(.*?)</{re.escape(tag)}>", s, re.S) if tag else []
chosen = (m[-1] if m else s).strip()
usage = d.get("usage") or {}
with open(tok, "w", encoding="utf-8") as fh:
    fh.write(str(usage.get("output_tokens", 0)))
with open(txt, "w", encoding="utf-8") as fh:
    fh.write(chosen + "\n")' "$out.json" "$out.txt" "$out.tok" "$tag"
      ;;
    *)
      echo "unknown GEN_RUNNER: $runner (expected: claude | codex | grok | agy)" >&2
      return 1
      ;;
  esac
}

if [ "${1:-}" = "gen" ]; then
  [ $# -lt 6 ] && exit 0
  D=$2 set_name=$3 v=$4 t=$5 r=$6
  out="$D/out/$set_name/gen/$v.t$t.r$r"
  [ -s "$out.txt" ] && exit 0
  task=$(get_task_line "$D/$set_name.txt" "$t")
  body=$(awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{f=0;next} !f' "$D/variants/$v.md")
  if [ -z "${body//[[:space:]]/}" ]; then
    msg=$task
  elif [[ "$body" == *'$ARGUMENTS'* ]]; then
    msg=${body//\$ARGUMENTS/$task}
  else
    msg="$body"$'\n\nARGUMENTS: '"$task"
  fi
  tag=$( [ -f "$D/tag.txt" ] && tr -d '\r\n' < "$D/tag.txt" || true )
  [ -n "$tag" ] && msg+=$'\n\n'"Put the final result inside <$tag></$tag> tags."
  run_gen_cli "${GEN_RUNNER:-claude}" "${GEN_MODEL:-}" "$D/out/empty" "$msg" "$out" "$tag" || true
  exit 0
fi

if [ "${1:-}" = "judge" ]; then
  [ $# -lt 5 ] && exit 0
  D=$2 set_name=$3 j=$4 b=$5
  name=${j%%:*}
  model=${j#*:}
  [ "$name" = "$model" ] && model=""
  j_safe=$(sanitize_judge_id "$j")
  out="$D/out/$set_name/judge/${j_safe}__$b"
  [ -s "$out.json" ] && exit 0
  t=$(printf '%s' "$b" | sed -E 's/.*\.t([0-9]+)\.r[0-9]+$/\1/')
  fmt=$(sed -nE 's/^- ([A-Za-z0-9_]+) \(gate\).*/"\1":"pass"|"fail",/p; s/^- ([A-Za-z0-9_]+) \(w[0-9]+\).*/"\1":n,/p' "$D/rubric.md" | tr -d '\n')
  rubric_lines=$(grep '^- ' "$D/rubric.md" || true)
  task_line=$(get_task_line "$D/$set_name.txt" "$t")
  response_text=$(cat "$D/out/$set_name/gen/$b.txt")
  p="You are grading an AI assistant's response to a user request. Score each criterion 1-5; be strict and calibrated: 3 is adequate, 5 is rare. Gate criteria are pass or fail.

${rubric_lines}

Reply with only one JSON object, no prose, no code fences:
{${fmt}\"note\":\"one sentence on the biggest weakness\"}

USER REQUEST:
${task_line}

RESPONSE:
${response_text}"
  E="$D/out/empty"
  case "$name" in
    claude)
      args=(-p --setting-sources "" --tools "" --no-session-persistence --system-prompt "You are a strict grader.")
      [ -n "$model" ] && args+=(--model "$model")
      printf '%s' "$p" | (cd "$E" && claude "${args[@]}") > "$out.tmp" 2> "$out.jerr" || true
      ;;
    codex)
      args=(exec --skip-git-repo-check --ephemeral -s read-only -C "$E" -o "$out.tmp")
      [ -n "$model" ] && args+=(-m "$model")
      codex "${args[@]}" "$p" </dev/null >/dev/null 2> "$out.jerr" || true
      ;;
    grok)
      args=(-p "$p" --sandbox read-only --permission-mode dontAsk)
      [ -n "$model" ] && args+=(--model "$model")
      (cd "$E" && grok "${args[@]}") </dev/null > "$out.tmp" 2> "$out.jerr" || true
      ;;
    agy)
      iso_p="Environment constraint: Do not call any tools or spawn subagents. Reply directly with only the single JSON object."$'\n\n'"$p"
      args=(--dangerously-skip-permissions --disable-slash-commands -p "$iso_p" --print-timeout 3m)
      [ -n "$model" ] && args+=(--model "$model")
      (cd "$E" && agy "${args[@]}") </dev/null > "$out.tmp" 2> "$out.jerr" || true
      ;;
    *)
      echo "unknown judge: $j" >&2
      exit 1
      ;;
  esac
  if grep -q '{' "$out.tmp" 2>/dev/null; then
    mv "$out.tmp" "$out.json"
  else
    mv "$out.tmp" "$out.err" 2>/dev/null || true
  fi
  exit 0
fi

if [ $# -lt 1 ]; then
  echo "usage: $0 <eval-dir> [set]" >&2
  exit 1
fi

D=$(cd "$1" && pwd)
set_name=${2:-tasks}
O="$D/out/$set_name"

if [ ! -s "$D/$set_name.txt" ]; then
  echo "missing or empty task file: $D/$set_name.txt" >&2
  exit 1
fi
if [ ! -s "$D/rubric.md" ]; then
  echo "missing or empty rubric: $D/rubric.md" >&2
  exit 1
fi
if [ ! -s "$D/judges.txt" ]; then
  echo "missing $D/judges.txt (add at least two lines of <runner>:<model>, e.g. claude:... and codex:...)" >&2
  exit 1
fi

mkdir -p "$O/gen" "$O/judge" "$D/out/empty"

arm_list=()
if [ -n "${ARMS:-}" ]; then
  read -r -a arm_list <<< "$ARMS"
else
  for f in "$D/variants"/*.md; do
    [ -e "$f" ] || continue
    arm_list+=("$(basename "$f" .md)")
  done
fi

if [ "${#arm_list[@]}" -eq 0 ]; then
  echo "no variant files found in $D/variants" >&2
  exit 1
fi

n=$(awk 'NF { c++ } END { print c + 0 }' "$D/$set_name.txt")
if [ "$n" -eq 0 ]; then
  echo "no non-empty tasks in $D/$set_name.txt" >&2
  exit 1
fi

reps=${REPS:-2}
jobs=${JOBS:-4}

for v in "${arm_list[@]}"; do
  for t in $(seq "$n"); do
    for r in $(seq "$reps"); do
      printf '%s\0%s\0%s\0%s\0%s\0' "$D" "$set_name" "$v" "$t" "$r"
    done
  done
done | xargs -0 -P "$jobs" -n 5 "$S" gen

has_gen=0
for f in "$O/gen"/*.txt; do
  [ -e "$f" ] && { has_gen=1; break; }
done

if [ "$has_gen" -eq 1 ]; then
  for f in "$O/gen"/*.txt; do
    [ -e "$f" ] || continue
    b=$(basename "$f" .txt)
    while IFS= read -r j; do
      [ -z "${j//[[:space:]]/}" ] && continue
      printf '%s\0%s\0%s\0%s\0' "$D" "$set_name" "$j" "$b"
    done < "$D/judges.txt"
  done | xargs -0 -P "$jobs" -n 4 "$S" judge
fi

gen_count=$(find "$O/gen" -maxdepth 1 -name '*.txt' | wc -l | tr -d ' ')
judge_count=$(find "$O/judge" -maxdepth 1 -name '*.json' | wc -l | tr -d ' ')
echo "done: ${gen_count} outputs, ${judge_count} judgments in $O"
