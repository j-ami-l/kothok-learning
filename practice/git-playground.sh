#!/usr/bin/env bash
# Makes a small git repo to break and repair: bash practice/git-playground.sh
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -e playground ]; then
    echo "playground/ is already there. Remove it yourself to start again: rm -r playground"
    exit 1
fi
git init -q -b main playground
cd playground
git config user.name "Learner"
git config user.email "learner@example.com"
printf 'Delivery in Dhaka: 60 taka\n' > prices.txt
git add prices.txt && git commit -qm "docs: add delivery price"
git switch -qc feat/new-price
printf 'Delivery in Dhaka: 70 taka\n' > prices.txt
git commit -qam "docs: raise delivery price"
git switch -q main
printf 'Delivery in Dhaka: 65 taka\n' > prices.txt
git commit -qam "docs: change delivery price a little"
echo "Ready. Now: cd playground, git log --oneline --graph --all, git merge feat/new-price"
