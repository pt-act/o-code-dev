#!/bin/bash
cd /Users/rna/Desktop/o-code-dev
echo "Cleaning and restarting O-Code..."
rm -rf packages/opencode/.turbo
rm -rf node_modules/.cache
bun dev
