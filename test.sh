#!/bin/bash
# Copies the hidden tests into the repo, runs the selected tests, writes reward 1 or 0.
mkdir -p /logs/verifier
cd /app
cp -r /tests/repo/. /app/
if python -m pytest -q -p no:cacheprovider $(cat /tests/test_ids.txt); then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
