# BlockImpact · v1.0.0

[繁體中文](README.zh-HK.md) · [Technical guide](docs/TECHNICAL.md) · [All eight tools](https://github.com/adrianckc/SOC-Investigation-Portfolio) · [License](LICENSE)

**BlockImpact shows which systems could be affected by blocking a domain or IP address.**<br>
列出封鎖網域或 IP 地址後可能受影響的系統。

Three days later, the exception has expired. Is it safe to block the domain?

**[Try online](https://adrianchoy.xyz/blockimpact#try-case)** · [Sample report (ZIP)](https://adrianchoy.xyz/assets/BlockImpact-zh-HK.zip)

The ZIP contains a separate scenario in Traditional Chinese. Unzip it and open the HTML in a browser.

**Offline simulation · 離線模擬**　IBM QRadar · Microsoft Sentinel · Splunk · Elastic<br>
Synthetic exports only. No live SIEM connection or model is required.

## What else would a block interrupt?

Run `docker compose up --build --wait --wait-timeout 120` in this checkout. Open [BlockImpact](http://127.0.0.1:8772) and select **01 Shared service**. For the eight-tool dashboard, launch [ClosureLens](https://github.com/adrianckc/ClosureLens-Public) and open `/workflow`. It can also run this analysis on its own.

Open Shared service and expand the shared address. Four names use the same address. Check the active exception, then select Invoices and compare the affected endpoints before proposing a narrower action.

**Expected result**

112 previously allowed connections span five endpoints and four applications. Two endpoints are critical. Past traffic estimates impact. The tool makes no firewall changes.

[Run the tests and check both report languages](docs/TECHNICAL.md#verification) · [View the example](examples/01%20Shared%20service.json)

By [Adrian Choy (@adrianckc)](https://github.com/adrianckc) · [PolyForm Noncommercial 1.0.0](LICENSE) · [Required notice](NOTICE) · [Third-party terms](THIRD_PARTY_NOTICES.md)<br>
For commercial use, contact the author separately. 商業用途請先與作者另議。

---

Review a proposed IP or domain against historical connection counts, service owners and expiring exceptions. The workspace has no enforcement or live lookup interface.

## Eight-tool SOC workflow

**Optional AI-agent integration:** [SOC MCP Hub v1.0.0 setup](https://github.com/adrianckc/ClosureLens-Public/blob/soc-mcp-v1.0.0/soc_mcp/README.md) provides eight read-only tools for pinned standalone ExposureLedger, BlockImpact, SightImpact and QueueTwin synthetic demonstrations via local stdio. This separate capability does not change the application, connect to live systems or authorize operational actions.

Compare a domain from confirmed ExposureLedger deliveries with historical traffic and exceptions. Supply its validity period and confidence before changing the target. Pass a service-owner check to ShiftTrace only after review. No rule is deployed.

Open **SOC workflow · Export this stage**. Check the parent investigation ID, tenant and subject. Confirm and download the stage. In [ClosureLens](https://github.com/adrianckc/ClosureLens-Public/blob/main/EIGHT_TOOLS.md), open [Analyses → Link files](http://127.0.0.1:8766/workflow), preview and apply. **Reports → Analysis files → Case** returns a native input you can reopen here. English and Hong Kong Traditional Chinese reports work with AI off.

**香港繁體中文**　可用 ExposureLedger 已確認送達的網域核對歷史連線。更改目標前須填寫有效期和信心水平。需要服務負責人覆核時，可建立 ShiftTrace 工作。系統不會封鎖流量。 在「SOC 調查流程 · 匯出此階段」核對主個案編號、租戶和調查對象，再到統一總覽的「專項分析 → 連結檔案」預覽。原始 JSON 含未遮蔽資料，請妥善保管。

`POST /workflow/stage` accepts the original case as the JSON string `document` with `tenant`, `subject`, `investigation_id` and `confirmed: true`. The `soc-study/v1` packet preserves the native case ID. Verify the scope and origin independently. This unmasked file contains a checksum without a signature.

[English PDF](samples/BlockImpact-en.pdf) · [繁體中文 PDF](samples/BlockImpact-zh-HK.pdf) · [English HTML](samples/BlockImpact-en.html) · [繁體中文 HTML](samples/BlockImpact-zh-HK.html) · [Mobile](samples/mobile.png)

![Interactive exercise](preview.png)

## Run the example

Use Python 3.12+ on a trusted workstation. The React build and synthetic cases are included. Local AI is optional and disabled by default. No vendor connection or account is needed.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

Open [the local workspace](http://127.0.0.1:8772). On Windows use **Start.cmd** after setup. On Linux and macOS use `.venv/bin/python`. Keep the service on loopback. Save edited cases before changing examples.

## Walk through a shared service

**Shared service** contains 112 previously allowed connections across five endpoints and four applications. Two endpoints are critical. Five denied connections are counted separately. Expand the shared address clue to see four names on the address. An active exception protects one of those observed names.

1. Select **Invoices** to locate three matching records with 57 allowed connections. Select **Endpoints** for the asset view.
2. Choose Domain and enter `invoice.vendor.example`. Recalculate. This exact scope covers 57 allowed connections. The exception now overlaps directly. The wider address still warrants investigation. The target editor reuses the confidence and dates of the loaded case.
3. Restore **Shared service**. Advance the review by three days. The indicator has expired, the protected name's exception has elapsed and the traffic count is unchanged. This control reassesses validity against the same historical data.
4. Open **Incomplete scope**. Zero observed matches coexist with partial coverage and unassessable traffic. The tool cannot infer a safe change from silence.

比較「共用服務」與「精確網域」。前者涉及 112 次獲准連線，後者為 57 次。有效例外、關鍵端點及共用位址均須與服務負責人核實。介面只有歷史影響分析，沒有防火牆或封鎖操作。

## Review contract

- Import authorized connection rows with unique `id`, `time`, `endpoint`, optional `app`, an `ip` or `domain` (prefer both), `result` of allowed or denied, and positive `count`. Supply non-overlapping counts. The same normalized row ID counts once. Conflicting copies are rejected. Use a single environment per case.
- Assign known endpoint and application IDs, owners and criticality in the editor. Unknown owners or incomplete inventory trigger review. One row maps to at most one app. Denied traffic contributes no incremental observed impact. Unknown destinations are counted separately when the target field is missing.
- The half-open activity window is `[as_of − lookback_days, as_of)`. The series uses 24-hour bins from its start. History needs analyst attestation and a covering interval. Changing `review_days` affects validity and exceptions only. A future review cannot predict future connections or exception renewals.
- Exact IP matching uses Python's [ipaddress](https://docs.python.org/3/library/ipaddress.html) with IPv4-mapped IPv6 normalized to IPv4. Network exceptions require strict network prefixes. Use ASCII domain labels with an optional single trailing dot. Name matching is case-insensitive and subdomain matching requires a label boundary. No wildcard, DNS, threat-feed or reputation queries are supported.
- Exception intervals and indicator validity include the start and exclude expiry. Direct overlaps can exist even without traffic. Associated conflicts require an observed allowed pairing of an IP and a protected name, or a matched name and a protected address. Multiple names on an address are a shared-hosting clue only. No transitive expansion of the proposed scope occurs.
- The primary flag follows this order of review. Check time validity and freshness, active exceptions, critical dependencies, shared addresses, missing data, confidence and other allowed traffic. All applicable flags remain available. Freshness is a user-specified threshold, not a prediction of maliciousness. A clean result still requires manual review. JSON findings always contain `"enforcement": false`.

## Reproduce and review

```sh
python app.py "examples/01 Shared service.json"
python -m unittest -v
```

The CLI examples use the environment with dependencies installed. See the [runbook](RUNBOOK.md) for all twelve SIEM presets, custom mappings, the API, masked reports, optional PDF setup, Ollama or another loopback model, and browser checks. Raw JSON and imported cases may contain sensitive values. Keep them outside Git. Reports use scoped aliases and omit user-entered text. Review times, counts and assumptions before sharing.

The tests exercise synthetic exports, including QRadar, Sentinel and Splunk, through import and re-analysis. Confirm field semantics, export completeness and scope independently. This is a single-user local lab.
