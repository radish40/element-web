#!/usr/bin/env bash
# Copyright 2026 radish40
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
umask 077

test -n "${DEPLOY_KEY:-}"
test -n "${KNOWN_HOSTS:-}"
directory=${1:-$HOME/.ssh}
install -d -m 0700 "$directory"
printf '%s\n' "$DEPLOY_KEY" | tr -d '\r' > "$directory/chat-deploy"
printf '%s\n' "$KNOWN_HOSTS" | tr -d '\r' > "$directory/known_hosts"
chmod 0600 "$directory/chat-deploy" "$directory/known_hosts"
ssh-keygen -y -f "$directory/chat-deploy" > /dev/null
ssh-keygen -F 132.226.127.9 -f "$directory/known_hosts" > /dev/null
