<div align="center">

<img src="https://raw.githubusercontent.com/khulnasoft-hq/.github/main/profile/assets/khulnasoft-app-icon.png" alt="KhulnaSoft" width="110"/>

# KhulnaSoft Ecosystem Registry

The centralized catalog of every project across the KhulnaSoft GitHub organizations — **[khulnasoft](https://github.com/khulnasoft) · [CVEDB](https://github.com/cvedb) · [netbpf](https://github.com/netbpf)** — **1,300+ repositories** classified, indexed, and mapped to commercial products.

</div>

---

## 📇 Contents

| File | Purpose |
|---|---|
| [`CATALOG.md`](CATALOG.md) | Human-readable catalog — flagship projects, security portfolio, per-category indexes |
| [`catalog.json`](catalog.json) | Machine-readable registry — every repo with metadata, inferred category, activity flags |
| [`scripts/refresh-catalog.sh`](scripts/refresh-catalog.sh) | Regenerate the catalog from the GitHub API |

## 🗺️ Ecosystem at a glance

- **982 original projects** · 326 forks · 98 active in last 90 days
- Top languages: Go, Python, TypeScript, JavaScript, Rust, Shell
- Categories: security, AI/ML, runtime & infra, data, devtools, web, embedded/IoT, mobile, blockchain, research

## 🔗 Commercial mapping

This registry is the sourcing layer for [SafeBase](https://github.com/khulnasoft-hq/safebase) and future KhulnaSoft commercial products — see the **Security portfolio** section of the catalog for components feeding the security pipeline.

## 🔄 Refresh

```bash
GH_TOKEN=... bash scripts/refresh-catalog.sh
```

Requires a token that can read `khulnasoft` org public repos (`repo` scope suffices for public data).
