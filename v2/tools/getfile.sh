#!/bin/bash
# getfile.sh url out - patient resumable download that honours the server's Retry-After
for i in $(seq 200); do
  code=$(curl -sS -L -m 1500 -C - -A "SceneReferenceCollector/1.0 (python-requests; low volume)" -D "$2.hdr" -o "$2.part" -w "%{http_code}" "$1" 2>>"$2.err")
  if [ "$code" = 200 ] || [ "$code" = 206 ]; then ct=$(grep -i '^content-type' "$2.hdr" | tail -n1); case "$ct" in *html*) rm -f "$2.part";; *) mv "$2.part" "$2"; rm -f "$2.hdr" "$2.err"; echo "ok $2"; exit 0;; esac; fi
  if [ "$code" = 429 ] && head -c 200 "$2.part" 2>/dev/null | grep -qi "doctype"; then rm -f "$2.part"; fi
  w=$(grep -i '^retry-after' "$2.hdr" | tail -n1 | tr -dc 0-9); echo "try $i code $code wait ${w:-3}" >> "$2.err"; sleep $(( ${w:-3} + 2 ))
done; echo "failed $2"; exit 1
