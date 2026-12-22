#!/bin/bash
# Makes real-limits.mcpb: one file that MCP apps such as Claude Desktop install with a click.
set -eu
cd "$(dirname "$0")/.."
d=$(mktemp -d) && mkdir "$d/data"
cp -r bin package.json LICENSE "$d/" && cp data/limits.json "$d/data/" && cp mcpb/manifest.json mcpb/icon.png "$d/"
npx -y @anthropic-ai/mcpb@latest pack "$d" "$PWD/real-limits.mcpb"
