#!/bin/bash
set -u
SRC="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPathCODEXOPENAI/FOURTH_IEEE_OpenJournalComputerSociety/REVISION_OJCS_20261130"
REPO=/home/one/SentinelPath
mkdir -p "$REPO/revision_results" "$REPO/manuscript_revision_ieee"
cp -r "$SRC/results/revision_results/." "$REPO/revision_results/" 2>/dev/null
cp "$SRC/scripts/"*.py "$SRC/scripts/"*.sh "$SRC/scripts/"*.tex "$SRC/scripts/"*.md "$SRC/scripts/"*.profile "$REPO/manuscript_revision_ieee/" 2>/dev/null
cp "$SRC/SUBMISSION_PACKAGE/READ_THIS_FIRST.md" "$REPO/manuscript_revision_ieee/" 2>/dev/null
cp "$SRC/SUBMISSION_PACKAGE/01_MANUSCRIPT/main.tex" "$REPO/manuscript_revision_ieee/main_revised.tex" 2>/dev/null
cd "$REPO" && git add -A && git status --short | wc -l
