from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import app, examples
from engine import analyze
from test_runtime import HEAD


class Impact(TestCase):
    def setUp(self):
        self.ip, self.dom, self.expired, self.empty, self.network = list(examples()["cases"].values())

    def test_allow_only_and_dedup(self):
        self.ip["connections"].append(self.ip["connections"][1])
        r = analyze(self.ip)
        self.assertEqual((r["allowed"], r["denied"], r["outside"], r["duplicates"]), (112, 5, 1, 1))
        self.assertEqual(sum(x["count"] for x in r["assets"]), 112)
        self.assertEqual(sum(x["count"] for x in r["apps"]), 112)
        self.assertEqual(sum(x["allowed"] for x in r["series"]), 112)
        self.assertEqual(
            (len(r["assets"]), r["critical_assets"], len(r["apps"]), r["critical_apps"]), (5, 2, 4, 1)
        )
        self.assertEqual((r["apps"][0]["id"], r["apps"][0]["count"]), ("Invoices", 57))
        self.assertEqual(r["flags"], ["EXCEPTION", "CRITICAL", "SHARED", "DEPENDENCY"])
        self.assertFalse(r["enforcement"])

    def test_conflicting_duplicates_rejected(self):
        self.ip["connections"].append(dict(self.ip["connections"][1], count=9000))
        with self.assertRaises(ValueError):
            analyze(self.ip)

    def test_ip_does_not_expand_from_dns_and_reverse(self):
        r = analyze(self.dom)
        self.assertEqual(r["allowed"], 57)
        self.assertEqual(len(r["shared"][0]["domains"]), 4)
        self.assertEqual(r["conflicts"][0]["scope"], "direct")
        self.assertEqual(analyze(self.ip)["conflicts"][0]["scope"], "associated")
        self.dom["indicator"]["value"] = "sync.other.example"
        r = analyze(self.dom)
        self.assertEqual(r["allowed"], 17)
        self.assertEqual(r["conflicts"][0]["scope"], "associated")

    def test_dns_boundary_and_case(self):
        self.dom["indicator"].update(value="OTHER.Example.", subdomains=True)
        self.dom["connections"].append(
            dict(self.dom["connections"][4], id="z", domain="notother.example", count=999)
        )
        self.assertEqual(analyze(self.dom)["allowed"], 59)
        self.dom["indicator"]["subdomains"] = False
        self.assertEqual(analyze(self.dom)["allowed"], 0)

    def test_parent_scope_catches_exact_child_exception(self):
        self.dom["indicator"].update(value="vendor.example", subdomains=True)
        self.assertIn("EXCEPTION", analyze(self.dom)["flags"])
        self.dom["indicator"]["subdomains"] = False
        self.assertNotIn("EXCEPTION", analyze(self.dom)["flags"])

    def test_planning_time_does_not_add_traffic(self):
        current = analyze(self.ip)
        later = analyze(self.expired)
        self.assertEqual(later["state"], "expired")
        self.assertEqual(current["matches"], later["matches"])
        self.assertEqual(later["conflicts"], [])
        self.assertEqual(later["disposition"], "EXPIRED")
        self.ip["review_days"] = 2
        self.assertEqual(analyze(self.ip)["conflicts"], [])

    def test_expiration_staleness_and_future(self):
        self.ip["freshness_days"] = 4
        self.assertEqual(analyze(self.ip)["state"], "stale")
        self.ip["indicator"]["issued"] = "2026-12-12T00:00:01Z"
        self.assertEqual(analyze(self.ip)["state"], "future")
        self.ip["indicator"]["issued"] = "2026-12-12T00:00:00Z"
        self.assertEqual(analyze(self.ip)["state"], "current")

    def test_window_start_inclusive_end_exclusive(self):
        self.ip["connections"] = [
            dict(self.ip["connections"][1], id=str(i), time=stamp, count=1)
            for i, stamp in enumerate(
                [
                    "2026-12-04T23:59:59Z",
                    "2026-12-05T00:00:00Z",
                    "2026-12-11T23:59:59Z",
                    "2026-12-12T00:00:00Z",
                ]
            )
        ]
        self.assertEqual([x["id"] for x in analyze(self.ip)["matches"]], ["1", "2"])

    def test_unknowns_are_retained(self):
        r = analyze(self.empty)
        self.assertEqual((r["allowed"], r["unknown"]), (0, 7))
        self.assertEqual(r["flags"], ["PARTIAL", "UNSCOPED", "CONFIDENCE"])
        self.empty["connections"][-1]["ip"] = "203.0.113.88"
        r = analyze(self.empty)
        self.assertIn("INVENTORY", r["flags"])
        self.assertEqual(r["unattributed"], 7)
        self.assertIsNone(r["assets"][0]["critical"])

    def test_direct_network_conflict_even_without_rows(self):
        self.network["connections"] = []
        r = analyze(self.network)
        self.assertEqual(r["conflicts"][0]["scope"], "direct")
        self.assertEqual(r["disposition"], "EXCEPTION")
        self.network["exceptions"] = []
        r = analyze(self.network)
        self.assertEqual(r["disposition"], "MANUAL")
        self.assertFalse(r["enforcement"])

    def test_ipv6_and_mapped_ipv4(self):
        self.ip["indicator"]["value"] = "::ffff:192.0.2.15"
        self.assertEqual(analyze(self.ip)["allowed"], 112)
        self.network["indicator"]["value"] = "2001:db8::1"
        self.network["connections"][-1]["ip"] = "2001:0DB8:0000::1"
        self.network["exceptions"][-1]["value"] = "2001:db8::/64"
        r = analyze(self.network)
        self.assertEqual(r["allowed"], 4)
        self.assertEqual(r["conflicts"][0]["scope"], "direct")

    def test_invalid_or_ambiguous_input(self):
        for change in [
            lambda o: o["indicator"].update(value="192.0.2.15/32"),
            lambda o: o["indicator"].update(value="fe80::1%eth0"),
            lambda o: o["indicator"].update(subdomains=True),
            lambda o: o["indicator"].update(kind="domain", value="*.example.test"),
            lambda o: o["indicator"].update(kind="domain", value="a.example.evil/"),
            lambda o: o["indicator"].update(kind="domain", value="192.0.2.15"),
            lambda o: o["connections"][1].update(count=True),
            lambda o: o["connections"][0].update(ip=None, domain=None),
            lambda o: o["exceptions"][1].update(value="198.51.100.1/24"),
            lambda o: o.update(lookback_days=0),
            lambda o: o["indicator"].update(expires=o["indicator"]["issued"]),
        ]:
            obj = deepcopy(self.ip)
            change(obj)
            with self.assertRaises(ValueError):
                analyze(obj)

    def test_read_only_analysis_and_masking(self):
        with (
            patch("socket.getaddrinfo", side_effect=AssertionError("DNS")),
            patch("socket.create_connection", side_effect=AssertionError("network")),
        ):
            self.assertFalse(analyze(self.ip)["enforcement"])
        with TestClient(app) as client:
            doc = (
                client.post("/reports/html", headers=HEAD, json={"case": self.ip, "options": {}})
                .raise_for_status()
                .text
            )
            for marker in ["192.0.2.15", "Invoices", "vendor.example", "ERP-01", "EX-1", "Payments"]:
                self.assertNotIn(marker, doc)
            for path in ["/block", "/deploy", "/enforce", "/lookup"]:
                self.assertEqual(client.post(path, headers=HEAD, json=self.ip).status_code, 404)
