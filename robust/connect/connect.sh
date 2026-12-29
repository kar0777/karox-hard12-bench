# connect.sh: the whole way from `karox mcp --tunnel` to a signed-in client, once per situation of port 443
set -u; D=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); cd "$W"; mkdir ws bin; cp "$D/tailscale" bin/; chmod +x bin/tailscale; export PATH="$W/bin:$PATH" TS_STATE="$W/ts.json"
echo "127.0.0.1 box.tail1234.ts.net" | sudo tee -a /etc/hosts > /dev/null
openssl req -x509 -newkey rsa:2048 -nodes -keyout k.pem -out c.pem -days 2 -subj /CN=box.tail1234.ts.net -addext "subjectAltName=DNS:box.tail1234.ts.net" 2> /dev/null; export SSL_CERT_FILE="$W/c.pem"
for kind in alone beside_a_dead_site; do
  if [ $kind = alone ]; then echo '{}' > ts.json; else echo '{"TCP":{"443":{"HTTPS":true}},"Web":{"box.tail1234.ts.net:443":{"Handlers":{"/":{"Proxy":"http://127.0.0.1:3001"}}}},"AllowFunnel":{"box.tail1234.ts.net:443":true}}' > ts.json; fi
  : > front.log; sudo "$(command -v python)" "$D/front.py" "$W/ts.json" "$W/front.log" "$W/c.pem" "$W/k.pem" 2> front.err & sleep 1
  KAROX_HOME="$W/home-$kind" python -m karox6 mcp --http 8765 --direct --root "$W/ws" --tunnel tailscale > out.txt 2>&1 & P=$!
  for i in $(seq 40); do grep -q "Approval code" out.txt && break; sleep 0.5; done
  URL=$(grep -oE "https://box[^ ?]*/mcp" out.txt | head -1); CODE=$(grep -oE "Approval code: *[A-Z0-9-]+" out.txt | awk '{print $NF}')
  echo "== $kind: $URL"; [ -z "$URL" ] && sed -E 's/token=[^ ]+/token=.../' out.txt | tail -15
  if timeout 60 python "$D/client.py" "$URL" "$CODE" > cl.txt 2>&1; then echo "RESULT $kind ok"; else echo "RESULT $kind FAIL"; grep -vE "^ +[|+ ]*(File|\^)" cl.txt | tail -8 | cut -c1-300; fi; grep -E "sign-in page|page |tools|->" cl.txt | head -6; echo "requests:"; cat front.log | sort | uniq -c
  kill -TERM $P; for i in $(seq 20); do kill -0 $P 2> /dev/null || break; sleep 0.5; done; kill -9 $P 2> /dev/null; wait $P 2> /dev/null; sudo pkill -f front.py; echo "routes left:"; python -c "import json;print(list(json.load(open('ts.json')).get('Web',{}).get('box.tail1234.ts.net:443',{}).get('Handlers',{})))"
done
