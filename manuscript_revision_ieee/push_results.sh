#!/bin/bash
# literal paths only
set -u
SRC="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPathCODEXOPENAI/FOURTH_IEEE_OpenJournalComputerSociety/REVISION_OJCS_20261130"
REPO=/home/one/SentinelPath
mkdir -p "$REPO/revision_results/20261130_task_families"
mkdir -p "$REPO/manuscript_revision_ieee"
cp -r "$SRC/results/revision_results/." "$REPO/revision_results/" 2>/dev/null
cp "$SRC/scripts/"*.sh "$SRC/scripts/"*.py "$SRC/scripts/"*.profile "$SRC/scripts/"*.md "$SRC/scripts/"*.tex "$REPO/manuscript_revision_ieee/" 2>/dev/null
cp "$SRC/README.md" "$REPO/manuscript_revision_ieee/README_REVISION.md" 2>/dev/null
cp "$SRC/SUBMISSION_PACKAGE/02_RESPONSE_TO_REVIEWERS/Response_to_Reviewers.md" "$REPO/manuscript_revision_ieee/" 2>/dev/null
cd "$REPO"
echo "=== files staged ==="
git add -A
git status --short | head -25
echo "..."
git status --short | wc -l
