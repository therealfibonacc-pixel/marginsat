#!/bin/sh
# Makes a folder that can be deployed to the Netlify project "margin-battles": the server function
# plus a copy of the battle page, so battles can be tried there before they change on marginsat.com.
#   sh tools/battle-server/pack.sh /tmp/margin-battles
set -e
here=$(cd "$(dirname "$0")" && pwd); site=$(cd "$here/../.." && pwd); out=${1:?give an output folder}
python3 "$site/tools/battle_pool.py"
mkdir -p "$out/public/assets/fonts" "$out/public/bank/fig"
cp -r "$here/netlify" "$here/netlify.toml" "$here/package.json" "$out/"
cp -r "$site/battle" "$out/public/"
cp "$site/assets/katex.css" "$out/public/assets/"
cp "$site"/assets/fonts/hanken-grotesk-latin-wght-normal.woff2 "$out/public/assets/fonts/"
cp "$site/favicon.svg" "$site/apple-touch-icon.png" "$out/public/"
grep -o 'bank/fig/[a-z0-9]*\.svg' "$site/battle/pool.json" | sort -u | while read -r f; do cp "$site/$f" "$out/public/$f"; done
printf '/ /battle/ 302\n' > "$out/public/_redirects"
