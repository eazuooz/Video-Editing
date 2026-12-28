#!/bin/bash
# Launch a production job with the D-drive job environment (d-drive-job-temp-cache-v2).
# usage: bash projects/ai-era-otaku/production/run.sh <command> [args...]
set -euo pipefail
cd /d/Github/VideoEditing
settings="$(node scripts/production-storage.cjs --job ai-era-otaku v1)"
while IFS= read -r line; do export "$line"; done < <(node -e 'const s=JSON.parse(require("fs").readFileSync(0,"utf8"));for(const d of s.directories)require("fs").mkdirSync(d,{recursive:true});for(const[k,v]of Object.entries(s.environment)){if(/^[A-Za-z_][A-Za-z0-9_]*$/.test(k))console.log(k+"="+v)}console.log("YAMYAM_UNITY_GI="+s.unityGiCache)' <<<"$settings")
exec "$@"
