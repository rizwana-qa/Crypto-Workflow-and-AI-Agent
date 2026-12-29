import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import ai_analysis


def candles():
    """30 flat days, with a known high on day 5 and a known low on day 20."""
    start = int(datetime(2026, 11, 1, tzinfo=timezone.utc).timestamp())
    rows = [{"time": start + i * 86400, "open": 100.0, "high": 101.0, "low": 99.0,
             "close": 100.0 + i % 2, "volume": 10.0} for i in range(30)]
    rows[4]["high"] = 150.0
    rows[19]["low"] = 50.0
    return rows


FACTS = {
    "latest_close": 45700.1, "average_close": 52902.35, "vs_average_pct": -13.61,
    "highest_price": 64520.3, "highest_price_date": "2026-11-20",
    "lowest_price": 40702.6, "lowest_price_date": "2026-12-04",
    "best_day": "2026-12-06 (7.8%)", "worst_day": "2026-12-04 (-13.89%)",
}
TABLE = "2026-12-05: close 41000.0\n2026-12-06: close 44198.0"


def errors(*observations, summary="Flat."):
    analysis = {"analysis_types": [], "observations": list(observations),
                "summary": summary, "limitations": "None."}
    return ai_analysis.grounding_errors(analysis, FACTS, TABLE)


class Facts(unittest.TestCase):
    def test_high_and_low_come_with_their_dates(self):
        with patch.object(ai_analysis, "fetch_candles", return_value=candles()):
            facts, _ = ai_analysis.get_facts()
        self.assertEqual(facts["highest_price_date"], "2026-11-05")
        self.assertEqual(facts["lowest_price_date"], "2026-11-20")


def answer(observation):
    return json.dumps({
        "analysis_types": [{"type": f"type {w}", "what_i_looked_at": "closes"} for w in "abcdef"],
        "observations": [observation] * 8,
        "summary": "One. Two. Three. Four. Five.",
        "limitations": "It cannot predict prices.",
    })


class Retry(unittest.TestCase):
    def test_unsupported_answer_is_retried(self):
        replies = [answer("The swing was 23817.7."), answer("The average is 52902.35.")]
        with patch.object(ai_analysis, "ask_groq", side_effect=replies):
            result = ai_analysis.get_analysis(FACTS, TABLE)
        self.assertEqual(result["observations"][0], "The average is 52902.35.")


class Grounding(unittest.TestCase):
    def test_accepts_supplied_values_in_common_formats(self):
        self.assertEqual(errors(
            "The latest close of 45,700.1 is 13.61% below the 52,902.35 average.",
            "The worst daily return was \u221213.89% on 2026\u201112\u201104.",
            "The highest price of 64520.3 was on 2026-11-20 and the lowest price on 2026-12-04.",
            "Over 30 days, with 7 recent days of volume.",
        ), [])

    def test_accepts_high_and_low_in_one_sentence_without_repeating_price(self):
        self.assertEqual(errors(
            "The highest price was on 2026-11-20, while the lowest fell on 2026-12-04."), [])

    def test_rejects_a_number_that_was_not_supplied(self):
        self.assertTrue(errors("The price swing was 23817.7."))

    def test_rejects_a_date_that_was_not_supplied(self):
        self.assertTrue(errors("A sharp fall happened on 2026-10-01."))

    def test_rejects_highest_price_on_the_best_day(self):
        self.assertTrue(errors("The highest price of 64,520.3 occurred on 2026-12-06."))

    def test_rejects_wrong_lowest_price_date_in_summary(self):
        self.assertTrue(errors(
            summary="The highest price was on 2026-11-20, while the lowest fell on 2026-12-05."))


if __name__ == "__main__":
    unittest.main()
