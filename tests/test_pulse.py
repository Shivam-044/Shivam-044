import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from unittest import mock

from scripts import pulse

TODAY = "2026-11-27"


def make_days(counts, end=TODAY):
    """counts: oldest-first list of ints ending at `end`."""
    end_d = date.fromisoformat(end)
    start = end_d - timedelta(days=len(counts) - 1)
    return [((start + timedelta(days=i)).isoformat(), c) for i, c in enumerate(counts)]


def payload_from(weeks):
    return {"data": {"user": {"contributionsCollection": {"contributionCalendar": {
        "weeks": [{"contributionDays": [{"date": d, "contributionCount": c} for d, c in w]}
                  for w in weeks]
    }}}}}


class ParseTests(unittest.TestCase):
    def test_parse_days_flattens_oldest_first(self):
        p = payload_from([[("2026-11-01", 1), ("2026-11-02", 2)], [("2026-11-03", 3)]])
        self.assertEqual(pulse.parse_days(p),
                         [("2026-11-01", 1), ("2026-11-02", 2), ("2026-11-03", 3)])

    def test_parse_days_raises_on_errors_payload(self):
        with self.assertRaises(ValueError):
            pulse.parse_days({"errors": [{"message": "Bad credentials"}]})


class MetricTests(unittest.TestCase):
    def test_total_is_sum_of_last_365(self):
        days = make_days([1] * 400)
        self.assertEqual(pulse.compute_metrics(days, TODAY).total, 365)

    def test_streak_counts_back_from_yesterday_when_today_zero(self):
        days = make_days([0, 1, 3, 0])
        self.assertEqual(pulse.compute_metrics(days, TODAY).streak, 2)

    def test_streak_includes_today_when_nonzero(self):
        days = make_days([0, 1, 3, 2])
        self.assertEqual(pulse.compute_metrics(days, TODAY).streak, 3)

    def test_active_30_counts_nonzero_days_in_last_30(self):
        days = make_days([5] * 10 + [0] * 17 + [1, 0, 2, 4])  # 31 trailing days incl. 4 recent
        last30 = [c for _, c in days[-30:]]
        self.assertEqual(pulse.compute_metrics(days, TODAY).active_30,
                         sum(1 for c in last30 if c))


class RenderTests(unittest.TestCase):
    def test_render_empty_week_is_flat_low_bar(self):
        days = make_days([0] * 84)
        svg = pulse.render_svg(pulse.compute_metrics(days, TODAY), days, "Shivam-044")
        root = ET.fromstring(svg)
        bars = [e for e in root.iter() if e.get("class") == "bar"]
        self.assertEqual(len(bars), 12)
        self.assertTrue(all(float(b.get("height")) == 2 for b in bars))

    def test_render_short_history_ok(self):
        days = make_days([1, 2, 0, 3, 0, 0, 1, 1, 2, 4])
        svg = pulse.render_svg(pulse.compute_metrics(days, TODAY), days, "Shivam-044")
        ET.fromstring(svg)

    def test_render_escapes_xml(self):
        days = make_days([1] * 84)
        svg = pulse.render_svg(pulse.compute_metrics(days, TODAY), days, "a&b<c")
        ET.fromstring(svg)

    def test_render_placeholder_shows_em_dash(self):
        svg = pulse.render_svg(pulse.Metrics(None, None, None), [], "Shivam-044")
        ET.fromstring(svg)
        self.assertIn("\u2014", svg)

    def test_render_stat_labels_fit_without_overlap(self):
        days = make_days([3] * 84)
        svg = pulse.render_svg(pulse.compute_metrics(days, TODAY), days, "Shivam-044")
        ns = "{http://www.w3.org/2000/svg}"
        labs = sorted((float(e.get("x")), len(e.text) * 7.3)
                      for e in ET.fromstring(svg).iter(ns + "text") if e.get("class") == "lab")
        self.assertEqual(len(labs), 3)
        self.assertLessEqual(labs[-1][0] + labs[-1][1], 880)
        for (x1, w1), (x2, _) in zip(labs, labs[1:]):
            self.assertLessEqual(x1 + w1 + 8, x2)


class MainTests(unittest.TestCase):
    def test_main_failure_leaves_existing_file(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "pulse.svg")
            with open(out, "wb") as f:
                f.write(b"OLD")
            env = {"GITHUB_TOKEN": "x", "USERNAME": "u", "PULSE_OUT": out}
            with mock.patch.dict(os.environ, env), \
                    mock.patch.object(pulse, "fetch_payload", side_effect=OSError("down")):
                code = pulse.main([])
            self.assertNotEqual(code, 0)
            with open(out, "rb") as f:
                self.assertEqual(f.read(), b"OLD")


if __name__ == "__main__":
    unittest.main()
