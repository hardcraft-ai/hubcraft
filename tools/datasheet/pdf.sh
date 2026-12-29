#!/bin/sh
# Prints the datasheet to PDF with a Chromium-family browser, run headless.
#   sh tools/datasheet/pdf.sh            (CHROME=/path/to/browser to name another one)
set -e
cd "$(dirname "$0")/../.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
perl -e 'alarm shift; exec @ARGV' 60 "$CHROME" --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=docs/datasheet/HubCraft-rev-A-datasheet.pdf \
  "file://$PWD/docs/datasheet/hubcraft-rev-a.html" 2>/dev/null
echo docs/datasheet/HubCraft-rev-A-datasheet.pdf
