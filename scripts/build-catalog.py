#!/usr/bin/env python3
"""build-catalog.py — classify KhulnaSoft org repos into catalog.json + CATALOG.md.
Inputs: /tmp/khulnasoft-repos.json, /tmp/repos-cvedb.json, /tmp/repos-netbpf.json (JSONL)."""
import json, re, datetime, glob, os
from collections import Counter

SOURCES = {
    '/tmp/khulnasoft-repos.json': 'khulnasoft',
    '/tmp/repos-cvedb.json': 'cvedb',
    '/tmp/repos-netbpf.json': 'netbpf',
    '/tmp/repos-nrelab.json': 'nrelab',
    '/tmp/repos-gpt-computer.json': 'gpt-computer',
    '/tmp/repos-ctxos.json': 'CtxOS',
    '/tmp/repos-rust-sdk.json': 'rust-sdk',
    '/tmp/repos-octotask.json': 'octotask',
    '/tmp/repos-iscexpo.json': 'iscexpo',
}

repos = []
for path, org in SOURCES.items():
    if not os.path.exists(path):
        continue
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        r['org'] = org
        repos.append(r)

CATS = {
 'security': r'cve|vuln|exploit|secur|threat|malware|honeypot|siem|cyber|pentest|incident|audit|forensic|osv|cveref|safe.?base|defen[cs]e|infosec|phishing|ransom|breach|ids|ips\b|waf|firewall|edr|xdr|soc\b|cert|ebpf|bpf\b|packet|netflow|ids\b',
 'ai-ml': r'\bai\b|gpt|llm|\bml\b|machine.?learn|neural|agent|copilot|langchain|ollama|transformer|openai|claude|gemini|chatbot|prompt|inference|rag\b|vector|embedding|fine.?tun|diffusion|whisper|speech|vision.?model|genai|aistudio',
 'runtime-infra': r'runtime|edge|deno|bun\b|node|wasm|worker|container|k8s|kubernetes|orchestrat|deploy|devops|terraform|docker|helm|gitops|serverless|lambda|microserv|grpc|service.?mesh|istio|envoy|cdn|edge.?comput|bare.?metal|vm\b|hypervisor|firecracker|unikernel|nri|ebpf|netbpf|kernel',
 'web-frontend': r'react|next\.?js|nextjs|vue|angular|svelte|frontend|web\b|ui\b|ux\b|dashboard|vercel|tailwind|css|html|landing|portfolio|blog|cms|wordpress|shopify|stripe|saas',
 'data': r'\bdb\b|database|sql|postgres|mysql|mongo|redis|sqlite|data\b|analytics|etl|pipeline|warehouse|lake|bi\b|superset|metabase|airflow|spark|kafka|flink|duckdb|clickhouse|elastic|opensearch|vector.?db|timeseries|influx|graph.?db|neo4j|cve|exploit',
 'devtools': r'\bcli\b|sdk|tool\b|devkit|framework|library|util|lint|format|prettier|eslint|oxlint|build|bundler|compiler|debugger|profiler|test\b|jest|vitest|playwright|cypress|mock|faker|generator|scaffold|boilerplate|template|starter|example|sample|demo|playground|sandbox|repl\b|terminal|tui\b|shell\b|bash|powershell|makefile|cmake|ninja|bazel|monorepo|turborepo|nx\b|pnpm|yarn|bun\b|deno\b|cargo|crates|npm\b|pip\b|maven|gradle|composer|nuget|gem\b|pub\b|helm|ansible|packer|vagrant|consul|nomad|vault|boundary|waypoint|wordlist',
 'embedded-iot': r'\biot\b|embedded|firmware|arduino|esp32|esp8266|raspberr|stm32|avr\b|pic\b|plc|scada|modbus|opc.?ua|industrial|ot\b|ics\b|sensor|actuator|mqtt|zigbee|zwave|ble\b|nfc|rfid|can\.?bus|uart|gpio|device|edge.?device|telemetry',
 'mobile': r'android|ios\b|iphone|mobile|flutter|react.?native|swift|kotlin|ipad|wearable|tablet',
 'blockchain': r'blockchain|crypto|bitcoin|ethereum|solidity|web3|nft|defi|smart.?contract|wallet|miner|chain|token|coin',
 'research': r'research|paper|experiment|poc\b|proof.?of.?concept|thesis|dissertation|study|survey|benchmark|evaluation|analysis|investigation|whitepaper|rfc\b',
 'docs-templates': r'template|boilerplate|starter|skeleton|scaffold|cookiecutter|awesome|curated|list\b|directory|index|registry|catalog|handbook|guide|tutorial|course|bootcamp|workshop|cheatsheet|reference|\.github',
}
COMPILED = {k: re.compile(v, re.I) for k, v in CATS.items()}
ORDER = ['security','blockchain','embedded-iot','mobile','ai-ml','data','runtime-infra','web-frontend','devtools','research','docs-templates']

def classify(r):
    text = ' '.join(filter(None, [r['name'], r['description'] or '', ' '.join(r['topics'] or [])]))
    for cat in ORDER:
        if COMPILED[cat].search(text):
            return cat
    return 'uncategorized'

cut = datetime.datetime(2026, 9, 26)
for r in repos:
    r['category'] = classify(r)
    r['active_90d'] = bool(r['pushed_at'] and datetime.datetime.fromisoformat(r['pushed_at'].replace('Z','+00:00')).replace(tzinfo=None) > cut)
    r['safeBase_relevant'] = r['category'] == 'security'

json.dump({'generated': datetime.date.today().isoformat(), 'orgs': sorted(set(r['org'] for r in repos)), 'total': len(repos), 'repos': repos},
          open('catalog.json','w'), indent=1)

def stars(r): return r['stargazers_count'] or 0
def key(r): return (stars(r), r['size'] or 0)

orig = [r for r in repos if not r['fork']]
forks = [r for r in repos if r['fork']]
active = [r for r in repos if r['active_90d']]
orgs = Counter(r['org'] for r in repos)
cats = Counter(r['category'] for r in orig)
langs = Counter((r['language'] or 'Unknown') for r in repos)

L = []
A = L.append
A("# KhulnaSoft Ecosystem Catalog\n")
A(f"> Auto-generated {datetime.date.today().isoformat()} · {len(repos)} repositories across {len(orgs)} GitHub organizations\n")
A("Orgs covered: " + ", ".join(f"[{o}](https://github.com/{o})" for o in sorted(orgs)) + "\n")
A("Machine-readable full index: [`catalog.json`](catalog.json)\n")
A("## Overview\n")
A("| Metric | Count |")
A("|---|---|")
A(f"| Total repositories | {len(repos)} |")
A(f"| Original projects | {len(orig)} |")
A(f"| Forks / mirrors | {len(forks)} |")
A(f"| Active (last 90 days) | {len(active)} |")
A(f"| Archived | {sum(1 for r in repos if r['archived'])} |\n")
A("### Repositories by org\n")
A("| Org | Repos | Originals |")
A("|---|---|---|")
for o, n in orgs.most_common():
    A(f"| [{o}](https://github.com/{o}) | {n} | {sum(1 for r in orig if r['org']==o)} |")
A("\n### By category (originals)\n")
A("| Category | Repos |")
A("|---|---|")
for c, n in cats.most_common():
    A(f"| {c} | {n} |")
A("\n### By language (top 10)\n")
A("| Language | Repos |")
A("|---|---|")
for l, n in langs.most_common(10):
    A(f"| {l} | {n} |")
A("")

flag = sorted([r for r in orig if not r['archived']], key=key, reverse=True)[:40]
A("## Flagship projects\n")
A("| Repo | Org | Category | Lang | ★ | Description |")
A("|---|---|---|---|---|---|")
for r in flag:
    desc = (r['description'] or '').replace('|','\\|')[:90]
    A(f"| [{r['name']}](https://github.com/{r['org']}/{r['name']}) | {r['org']} | {r['category']} | {r['language'] or '—'} | {stars(r)} | {desc} |")
A("")

sec = sorted([r for r in orig if r['category']=='security' and not r['archived']], key=lambda r: (stars(r), r['pushed_at'] or ''), reverse=True)
A("## Security portfolio (SafeBase foundations)\n")
A("| Repo | Org | Lang | ★ | Status | Description |")
A("|---|---|---|---|---|---|")
for r in sec:
    status = "active" if r['active_90d'] else "dormant"
    desc = (r['description'] or '').replace('|','\\|')[:80]
    A(f"| [{r['name']}](https://github.com/{r['org']}/{r['name']}) | {r['org']} | {r['language'] or '—'} | {stars(r)} | {status} | {desc} |")
A("")

for cat in ORDER + ['uncategorized']:
    items = sorted([r for r in orig if r['category']==cat and not r['archived']], key=key, reverse=True)[:15]
    if not items: continue
    A(f"## {cat.replace('-',' ').title()}\n")
    A("| Repo | Org | Lang | ★ | Description |")
    A("|---|---|---|---|---|")
    for r in items:
        desc = (r['description'] or '').replace('|','\\|')[:80]
        A(f"| [{r['name']}](https://github.com/{r['org']}/{r['name']}) | {r['org']} | {r['language'] or '—'} | {stars(r)} | {desc} |")
    A("")

A("---\n*Full repo index with metadata: `catalog.json`. Regenerate via `scripts/refresh-catalog.sh`.*")
open('CATALOG.md','w').write('\n'.join(L))
print(f"catalog.json: {len(repos)} repos across {len(orgs)} orgs | CATALOG.md written")
