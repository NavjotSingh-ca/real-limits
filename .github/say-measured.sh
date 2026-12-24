#!/bin/bash
# Used by the monthly run. Puts the numbers for new versions on the branch measured/latest, and keeps one open issue
# about it up to date. It never touches the main branch, so nothing is published until somebody merges that branch.
set -euo pipefail
report=$1 branch=measured/latest repository="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY"
run="$repository/actions/runs/$GITHUB_RUN_ID" body=$(mktemp)
title="Measured on $(date -u +%F): ${VERSIONS:=0} numbers for new versions, ${CHANGED:=0} of them changed"

{
  if [ "${TOTAL:=0}" -lt 300 ]; then
    title="Measured on $(date -u +%F): something went wrong"
    echo "Only $TOTAL numbers were measured, and it should be about 1,000. The [log]($run) says why. Nothing has to be done: the published numbers stay as they are, and the next run is in a month."
  elif ! python3 site/build.py >&2; then
    title="Measured on $(date -u +%F): the website could not be built"
    echo "The new numbers do not fit into the website. The [log]($run) says why. Nothing has to be done: the published numbers stay as they are."
  elif [ -z "$(git status --porcelain)" ]; then
    echo "There are no new versions. Nothing has to be done."
  else
    git config user.name "github-actions[bot]"
    git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
    git switch -qC "$branch"
    git add -A
    git commit -qm "Measured on GitHub: $VERSIONS numbers for new versions"
    git push -qf origin "$branch" >&2
    echo "Nothing has to be done: the published numbers are still right for the versions they name."
    echo
    echo "To publish the numbers for the new versions too: [look at the changes]($repository/compare/main...$branch?expand=1), press \"Create pull request\", wait for the green check mark, and press \"Merge\". If the mark is red, close it and leave everything as it is."
    [ "$CHANGED" = 0 ] || printf '\n%s limits are different in a new version. They were measured twice. Read them below before you publish, because a note or a fix may need other words now.\n' "$CHANGED"
  fi
  echo
  echo "This issue is updated every month. [Full log]($run), kept for 90 days."
  echo
  cat "$report"
} > "$body.all"
# GitHub takes 65,536 characters.
python3 -c 'import sys; t = open(sys.argv[1], encoding="utf-8").read(); open(sys.argv[2], "w", encoding="utf-8").write(t if len(t) < 60000 else t[:60000].rsplit("\n", 1)[0] + "\n\nThe rest is in the log.")' "$body.all" "$body"

gh label create measured --color ffc800 --description "The monthly run" --force
open=$(gh issue list --label measured --state open --json number,author --jq '[.[] | select(.author.is_bot)][0].number // empty')
if [ -n "$open" ]; then
  gh issue edit "$open" --title "$title" --body-file "$body"
else
  gh issue create --title "$title" --body-file "$body" --label measured
fi
