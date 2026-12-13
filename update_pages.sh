#!/usr/bin/env bash
# Optionally push unpushed local commits, manually trigger the
# "Deploy Hugo Website to GitHub Pages" workflow using GitHub CLI,
# then optionally watch the run.

# Set these variables as needed
REPO="shunsukematsuno/shunsukematsuno.github.io"  # Replace with your repo if different
WORKFLOW_NAME="Deploy Hugo Website to GitHub Pages"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check for unpushed committed changes before triggering deployment
branch=$(git -C "$REPO_DIR" rev-parse --abbrev-ref HEAD 2>/dev/null)
upstream=$(git -C "$REPO_DIR" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)
push_args=()

if [ -z "$upstream" ] && [ -n "$branch" ] && [ "$branch" != "HEAD" ]; then
  if git -C "$REPO_DIR" show-ref --verify --quiet "refs/remotes/origin/$branch"; then
    upstream="origin/$branch"
    push_args=(-u origin "$branch")
  fi
fi

if [ -n "$upstream" ]; then
  unpushed_count=$(git -C "$REPO_DIR" rev-list --count "$upstream..HEAD" 2>/dev/null || echo 0)
  if [ "$unpushed_count" -gt 0 ]; then
    echo "You have $unpushed_count unpushed commit(s) on '$branch' (ahead of '$upstream'):"
    echo
    git -C "$REPO_DIR" --no-pager log --oneline --no-decorate --color=auto "$upstream..HEAD"
    echo
    git -C "$REPO_DIR" --no-pager diff --stat --color=auto "$upstream..HEAD"
    echo

    while true; do
      if ! read -r -p "Do you want to push these changes first? [Y/n/c]: " push_choice; then
        echo
        echo "Cancelled."
        exit 1
      fi
      push_choice=${push_choice:-Y}
      case "$push_choice" in
        [Yy]|[Yy][Ee][Ss])
          if ! git -C "$REPO_DIR" push "${push_args[@]}"; then
            echo "Failed to push changes. Aborting."
            exit 1
          fi
          echo
          break
          ;;
        [Nn]|[Nn][Oo])
          echo "Skipping push; proceeding with remote state."
          echo
          break
          ;;
        [Cc]|[Cc][Aa][Nn][Cc][Ee][Ll])
          echo "Cancelled."
          exit 1
          ;;
        *)
          echo "Invalid choice '$push_choice'. Please enter Y (push), n (skip), or c (cancel)."
          ;;
      esac
    done
  fi
elif [ -n "$branch" ] && [ "$branch" != "HEAD" ]; then
  echo "Note: branch '$branch' has no upstream tracking branch; skipping unpushed-commit check."
fi

# Get the workflow ID for the deploy workflow (last column of `gh workflow list`)
WORKFLOW_ID=$(gh workflow list --repo "$REPO" | grep "$WORKFLOW_NAME" | awk '{print $NF}')

if [ -z "$WORKFLOW_ID" ]; then
  echo "Could not find workflow named '$WORKFLOW_NAME' in $REPO"
  exit 1
fi

# Ask user to confirm
read -r -p "Are you sure you want to trigger the workflow? [Y/n]: " confirm
confirm=${confirm:-Y}
if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
  echo "Workflow not triggered."
  exit 1
fi

# Remember when we triggered it (a few seconds early, to allow for clock skew),
# so we can find the run this trigger created.
since=$(date -u -d '-10 seconds' +%Y-%m-%dT%H:%M:%SZ)

# Trigger the workflow
if ! gh workflow run "$WORKFLOW_ID" --repo "$REPO"; then
  echo "Failed to trigger workflow '$WORKFLOW_NAME'."
  exit 1
fi

echo
echo "Triggered workflow '$WORKFLOW_NAME' ($WORKFLOW_ID) on $REPO"

# `gh workflow run` does not return the run ID, so wait for the new run to appear.
echo -n "Waiting for the run to start"
run_id=""
run_url=""
for _ in $(seq 1 20); do
  read -r run_id run_url < <(
    gh run list --repo "$REPO" --workflow "$WORKFLOW_ID" --event workflow_dispatch \
      --limit 5 --json databaseId,createdAt,url \
      --jq "map(select(.createdAt >= \"$since\")) | .[0] // empty | \"\(.databaseId) \(.url)\"" \
      2>/dev/null
  )
  [ -n "$run_id" ] && break
  echo -n "."
  sleep 3
done
echo

if [ -z "$run_id" ]; then
  echo "Could not find the new run yet. To find and monitor it later, run:"
  echo "  gh run list --repo $REPO --workflow $WORKFLOW_ID --limit 3"
  echo "  gh run watch --repo $REPO"
  exit 0
fi

echo "Run: $run_url"
echo

# Ask whether to monitor now
read -r -p "Do you want to monitor the run now? [Y/n]: " monitor
monitor=${monitor:-Y}
if [[ "$monitor" =~ ^[Yy]$ ]]; then
  gh run watch "$run_id" --repo "$REPO" --exit-status
  status=$?
  echo
  if [ $status -eq 0 ]; then
    echo "Deployment finished successfully."
  else
    echo "Deployment failed. See: $run_url"
    echo "Failed step logs: gh run view $run_id --repo $REPO --log-failed"
  fi
  exit $status
else
  echo "Not monitoring. To monitor it later, run:"
  echo "  gh run watch $run_id --repo $REPO"
fi
