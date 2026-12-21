def describe(c, r, tr, stamp):
    labels = {
        "FUTURE": tr("Indicator not yet valid", "指標尚未生效"),
        "STALE": tr("Revalidate aging intelligence", "重新核實過時情報"),
        "EXPIRED": tr("Indicator expired", "指標已失效"),
        "EXCEPTION": tr("Resolve an active exception", "先處理有效例外"),
        "CRITICAL": tr("Consult critical service owners", "聯絡關鍵服務負責人"),
        "SHARED": tr("Investigate possible shared infrastructure", "調查共用基礎設施的可能性"),
        "PARTIAL": tr("Incomplete historical coverage", "歷史覆蓋不完整"),
        "UNSCOPED": tr("Some destinations cannot be assessed", "部分目的地無法評估"),
        "INVENTORY": tr("Reconcile missing inventory or owners", "補回資產資料或負責人"),
        "CONFIDENCE": tr("Seek independent corroboration", "尋求獨立佐證"),
        "DEPENDENCY": tr("Verify observed dependencies", "核實已觀察的依賴關係"),
        "MANUAL": tr("Manual assessment required", "須人手評估"),
    }

    def critical(x):
        return tr("Unknown", "未明") if x is None else tr("Yes", "是") if x else tr("No", "否")

    def rows(key, prefix):
        return [
            (
                prefix + str(i + 1),
                v["count"],
                critical(v["critical"]),
                tr("Listed", "已列明") if v["owner"] else tr("Missing", "缺失"),
            )
            for i, v in enumerate(r[key])
        ]

    columns = tr(["Reference", "Connections", "Critical", "Owner"], ["編號", "連線", "關鍵", "負責人"])
    q = r["denied"]
    u = r["unknown"]
    p = r["critical_apps"]
    return dict(
        title=tr("Indicator impact review", "指標影響覆核"),
        status=labels[r["disposition"]],
        summary=tr(
            f"At {stamp(r['review'])}, the review linked past allowed traffic to {p} "
            f"critical application{'s' if p != 1 else ''}. "
            f"The count excludes {q} denied and {u} unassessable connections. No changes were made.",
            f"於 {stamp(r['review'])} 覆核，歷史獲准連線涉及 {p} 個關鍵應用程式。影響數字不包括 {q} 次已拒絕及 {u} 次無法評估的連線。未有更改任何設定。",
        ),
        metrics=list(
            zip(
                tr(
                    ["Allowed", "Endpoints", "Applications", "Critical endpoints"],
                    ["獲准連線", "端點", "應用程式", "關鍵端點"],
                ),
                r["metrics"].values(),
            )
        ),
        checks={
            "VALIDITY": tr(
                f"Check scope and validity with the intelligence owner. Expiry is {stamp(r['expires'])}.",
                f"向情報負責人核實範圍及有效期。指標於 {stamp(r['expires'])} 失效。",
            ),
            "EXCEPTIONS": tr(
                f"Check {len(r['conflicts'])} exception conflict{'s' if len(r['conflicts']) != 1 else ''}. "
                f"Multiple names appeared on {len(r['shared'])} address{'es' if len(r['shared']) != 1 else ''}.",
                f"核對 {len(r['conflicts'])} 項例外衝突及 {len(r['shared'])} 個對應多個名稱的位址。",
            ),
            "OWNERS": tr(
                "Verify business use and alternatives with the affected owners.",
                "與相關負責人核實業務用途及替代方案。",
            ),
        },
        limit=tr(
            "Observed connections do not establish business necessity, harm or future volume. Shared names are a clue. No indicator lookup or enforcement is performed.",
            "觀察到的連線無法證實業務需要、危害或未來流量。多個名稱只屬線索。沒有查詢外部情報或執行封鎖。",
        ),
        tables=[
            (
                tr("Review flags", "覆核項目"),
                tr(["Item", "Finding"], ["編號", "結果"]),
                [(i + 1, labels[v]) for i, v in enumerate(r["flags"])],
            ),
            (tr("Applications", "應用程式"), columns, rows("apps", "A")),
            (tr("Endpoints", "端點"), columns, rows("assets", "E")),
            (
                tr("Active exceptions", "有效例外"),
                tr(["Reference", "Match", "Expiry"], ["編號", "配對", "到期"]),
                [
                    (
                        "X" + str(i + 1),
                        tr("Direct", "直接") if v["scope"] == "direct" else tr("Associated", "相關"),
                        stamp(v["end"]),
                    )
                    for i, v in enumerate(r["conflicts"])
                ],
            ),
        ],
    )
