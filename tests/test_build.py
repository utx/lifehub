import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import fetch_private  # noqa: E402

# 8pm Thursday 15 October 2026 in Sydney (AEDT, UTC+11).
NOW = datetime(2026, 10, 15, 9, 0, tzinfo=timezone.utc)


def sample() -> dict:
    return {
        "generated_at": "2026-10-15T03:30:00+11:00",
        "teams": [
            {"id": "sydney-fc", "name": "Sydney FC", "featured": False, "fixtures": []},
            {
                "id": "man-utd",
                "name": "Manchester United",
                "featured": True,
                "fixtures": [
                    {
                        "opponent": "Arsenal",
                        "home": False,
                        "competition": "Premier League",
                        "kickoff": "2026-10-25T16:30:00+00:00",
                        "url": "https://example.com/arsenal",
                    },
                    {
                        "opponent": "Liverpool",
                        "home": True,
                        "competition": "Premier League",
                        "kickoff": "2026-10-18T16:30:00+01:00",
                        "broadcast": ["Stan Sport"],
                        "preview": "Big one at Old Trafford.",
                        "talking_points": ["One", "Two", "Three", "Four", "Five <script>"],
                        "url": "https://example.com/liverpool",
                    },
                    {
                        "opponent": "Chelsea",
                        "home": True,
                        "kickoff": "2026-10-01T20:00:00+01:00",
                    },
                ],
            },
        ],
        "big_matches": [],
        "live_sport": [
            {
                "title": "Matildas v Brazil",
                "start": "2026-10-28T19:30:00+11:00",
                "transport": "light rail",
                "nearest_station": "Moore Park",
                "url": "https://example.com/matildas",
            },
            {"title": "Finished yesterday", "start": "2026-10-14", "url": "https://example.com/old"},
            {"title": "No link", "start": "2026-10-20"},
            {"title": "Bad link", "start": "2026-10-20", "url": "javascript:alert(1)"},
        ],
        "son": [],
        "daughter": [
            {
                "title": "Craft <b>fair</b>",
                "start": "2026-10-10",
                "end": "2026-10-20",
                "url": "https://example.com/craft",
            }
        ],
        "family_fun": [],
        "horizon": [
            {
                "title": "Rugby World Cup 2027",
                "start": "2027-10",
                "end": "2027-11",
                "status": "new",
                "key_dates": [
                    {"date": "2027-02", "label": "Tickets on sale"},
                    {"date": "2026-01", "label": "Already happened"},
                ],
            },
            {"title": "Over", "start": "2026-07"},
        ],
        "notes": [],
    }


class NormalizeTests(unittest.TestCase):
    def setUp(self):
        self.briefing, self.report = build.normalize(sample(), NOW)

    def test_featured_team_first_and_fixtures_sorted(self):
        teams = self.briefing["teams"]
        self.assertEqual(teams[0]["name"], "Manchester United")
        self.assertEqual([f["opponent"] for f in teams[0]["fixtures"]], ["Liverpool", "Arsenal"])

    def test_talking_points_capped_and_rendered(self):
        fixture = self.briefing["teams"][0]["fixtures"][0]
        self.assertEqual(fixture["talking_points"], ["One", "Two", "Three", "Four"])
        page = build.render_page(self.briefing, NOW)
        self.assertIn("What to watch", page)
        self.assertIn("Big one at Old Trafford.", page)
        self.assertNotIn("<script>", page)

    def test_past_and_invalid_items_dropped(self):
        self.assertEqual([ev["title"] for ev in self.briefing["live_sport"]], ["Matildas v Brazil"])
        self.assertEqual(len(self.report.warnings), 2)  # "No link" and "Bad link"
        self.assertEqual(self.report.errors, [])

    def test_running_event_kept(self):
        self.assertEqual(len(self.briefing["daughter"]), 1)

    def test_horizon_filters_past(self):
        horizon = self.briefing["horizon"]
        self.assertEqual([h["title"] for h in horizon], ["Rugby World Cup 2027"])
        self.assertEqual([kd["label"] for kd in horizon[0]["key_dates"]], ["Tickets on sale"])

    def test_naive_generated_at_is_an_error(self):
        data = sample()
        data["generated_at"] = "2026-10-15T03:30:00"
        _, report = build.normalize(data, NOW)
        self.assertTrue(report.errors)


class FormatTests(unittest.TestCase):
    def test_kickoff_shown_in_sydney_time(self):
        kickoff = build.parse_dt("2026-10-18T16:30:00+01:00")
        self.assertEqual(build.fmt_kickoff(kickoff, True, NOW.date()), "Mon 19 Oct · 2:30am")
        self.assertIn("Sun night", build.early_hours_badge(kickoff, True))

    def test_unconfirmed_kickoff_uses_venue_date(self):
        kickoff = build.parse_dt("2026-10-18T12:00:00+01:00")
        self.assertEqual(build.fmt_kickoff(kickoff, False, NOW.date()), "Sun 18 Oct · time TBC")
        self.assertEqual(build.early_hours_badge(kickoff, False), "")

    def test_partial_dates(self):
        self.assertEqual(build.parse_partial("2027-10")[2], "Oct 2027")
        self.assertEqual(build.parse_partial("2027")[1].isoformat(), "2027-12-31")
        self.assertIsNone(build.parse_partial("late 2027"))


class RenderTests(unittest.TestCase):
    def test_page_escapes_text_and_drops_unsafe_links(self):
        briefing, _ = build.normalize(sample(), NOW)
        page = build.render_page(briefing, NOW)
        self.assertIn("Craft &lt;b&gt;fair&lt;/b&gt;", page)
        self.assertNotIn("javascript:", page)
        self.assertIn("Moore Park light rail", page)
        self.assertIn("On now · until Tue 20 Oct", page)

    def write_seed(self, tmp: str) -> Path:
        seed = Path(tmp) / "briefing.json"
        seed.write_text(json.dumps({"generated_at": None, "teams": [], "notes": ["First run pending."]}))
        return seed

    def test_deal_ending_soon_and_online(self):
        data = sample()
        data["deals"] = [
            {
                "title": "Boot sale",
                "start": "2026-10-10",
                "end": "2026-10-16",
                "venue": "Online",
                "summary": "Up to 40% off football boots.",
                "url": "https://example.com/boots",
            }
        ]
        briefing, report = build.normalize(data, NOW)
        self.assertEqual(report.warnings[-1:], ["live_sport[3]: needs 'title', 'url' and a 'start' date"])
        page = build.render_page(briefing, NOW)
        self.assertIn("Ends soon", page)
        self.assertIn('id="deals"', page)
        self.assertNotIn("ticker", page)

    def test_groceries(self):
        data = sample()
        data["groceries"] = [
            {"item": "Blueberries", "store": "Woolworths", "price": "$2.50", "was": "$5.00",
             "saving": "Half price", "ends": "2026-10-20", "url": "https://example.com/b"},
            {"item": "Old special", "store": "Coles", "price": "$1", "ends": "2026-10-13",
             "url": "https://example.com/o"},
            {"item": "No link", "store": "Aldi", "price": "$1"},
        ]
        briefing, report = build.normalize(data, NOW)
        self.assertEqual([g["item"] for g in briefing["groceries"]], ["Blueberries"])
        self.assertIn("groceries[2]: needs 'item', 'store', 'price' and 'url'", report.warnings)
        page = build.render_page(briefing, NOW)
        self.assertIn("shelf-tag--woolworths", page)
        self.assertIn("Ends Tue 20 Oct", page)

    def test_local_news_kept_for_a_week(self):
        data = sample()
        data["local"] = [
            {"title": "Fresh news", "kind": "news", "start": "2026-10-12", "url": "https://example.com/1"},
            {"title": "Stale news", "kind": "news", "start": "2026-10-01", "url": "https://example.com/2"},
            {"title": "School fete", "start": "2026-10-24", "venue": "A School", "url": "https://example.com/3"},
        ]
        briefing, _ = build.normalize(data, NOW)
        self.assertEqual([ev["title"] for ev in briefing["local"]], ["Fresh news", "School fete"])
        page = build.render_page(briefing, NOW)
        self.assertIn("News · Mon 12 Oct", page)
        self.assertIn('href="#local"', page)
        self.assertIn('href="#arts"', page)

    def test_holidays_hidden_when_empty_and_book_by(self):
        briefing, _ = build.normalize(sample(), NOW)
        page = build.render_page(briefing, NOW)
        self.assertNotIn('id="holidays"', page)
        self.assertNotIn('href="#holidays"', page)

        data = sample()
        data["holidays"] = [
            {"title": "Coding camp", "start": "2026-10-20", "end": "2026-10-22",
             "book_by": "2026-10-18", "url": "https://example.com/camp"},
        ]
        briefing, _ = build.normalize(data, NOW)
        page = build.render_page(briefing, NOW)
        self.assertIn('id="holidays"', page)
        self.assertIn('href="#holidays"', page)
        self.assertIn("Book by Sun 18 Oct", page)

    def test_days_planner_uses_picks_then_falls_back(self):
        data = sample()
        data["days"] = [
            {"date": "2026-10-15", "weather": "Sunny, 27°",
             "picks": [{"title": "Beach by ferry", "who": "Everyone", "url": "https://example.com/beach"},
                       {"title": "No link"}]},
            {"date": "2026-10-01", "picks": [{"title": "Old", "url": "https://example.com/old"}]},
        ]
        briefing, report = build.normalize(data, NOW)
        self.assertEqual([p["title"] for p in briefing["days"][NOW.date()]["picks"]], ["Beach by ferry"])
        self.assertIn("days[0].picks[1]: needs 'title' and 'url'", report.warnings)
        page = build.render_page(briefing, NOW)
        self.assertIn('id="days"', page)
        self.assertIn("Sunny, 27°", page)
        # Sat 17 Oct has no picks, so the day falls back to what's on: Craft fair.
        self.assertEqual([p["title"] for p in build.auto_picks(briefing, NOW.date().replace(day=17))], ["Craft <b>fair</b>"])
        self.assertEqual(page.count('class="day"'), 4)

        briefing["weather"] = {"2026-10-16": "Showers, 22°, 60% chance of rain"}
        self.assertIn("Showers, 22°", build.render_page(briefing, NOW))

    def test_seed_briefing_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            seed = self.write_seed(tmp)
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--data", str(seed), "--out", str(Path(tmp) / "site")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            page = (Path(tmp) / "site" / "index.html").read_text()
            self.assertIn("Waiting for the first nightly run", page)

    def test_require_fresh_rejects_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            seed = self.write_seed(tmp)
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--check", "--data", str(seed), "--require-fresh", "3"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)

    def test_stamp_sets_generated_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "briefing.json"
            path.write_text(json.dumps({"generated_at": "2020-01-01T00:00:00+11:00", "teams": []}))
            build_run = [sys.executable, str(ROOT / "scripts" / "build.py"), "--data", str(path)]
            self.assertEqual(subprocess.run(build_run + ["--stamp"], capture_output=True).returncode, 0)
            fresh = subprocess.run(build_run + ["--check", "--require-fresh", "1"], capture_output=True)
            self.assertEqual(fresh.returncode, 0, fresh.stderr)

    def test_invalid_json_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "briefing.json"
            bad.write_text("{not json")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--check", "--data", str(bad)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("not valid JSON", result.stderr)


if __name__ == "__main__":
    unittest.main()


class WeatherTests(unittest.TestCase):
    def test_summarise(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import weather

        daily = {"time": ["2026-12-14", "2026-12-15"], "weather_code": [51, 0],
                 "temperature_2m_max": [34.2, 27.6], "precipitation_probability_max": [67, 5]}
        self.assertEqual(weather.summarise(daily), {
            "2026-12-14": "Drizzle, 34°, 67% chance of rain",
            "2026-12-15": "Clear, 28°",
        })


class FetchPrivateTests(unittest.TestCase):
    def test_finds_calendar_images_and_newsletter_pdfs(self):
        page = """
          <img alt="Term 4 Calendar.jpg" src="./media_abc.jpg?width=750&amp;format=jpg" width="1654">
          <img alt="School logo" src="./logo.png">
          <img alt="Principal Update Week 2" src="./media_def.jpg?width=750" width="4504">
          <a href="/files/Newsletter_T3.pdf">Newsletter - Term 3</a>
          <a href="/files/menu.pdf">Canteen menu</a>
        """
        files = fetch_private.find_files(page, "https://school.example/school-life/events")
        urls = [url for _, url, _ in files]
        self.assertEqual(len(files), 3)
        self.assertIn("https://school.example/school-life/media_abc.jpg?width=1654&format=jpg", urls)
        self.assertIn("https://school.example/school-life/media_def.jpg?width=2000&format=jpg", urls)
        self.assertIn("https://school.example/files/Newsletter_T3.pdf", urls)
