"""
Maddy's Splattercolor Survey Data Analysis
==========================================

This is a quick program to perform data analysis on my Splattercolor Screen
survey.
"""

import csv
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from typing import TypedDict

FILENAME = "in/splattercolor.csv"


class ScreenSensitivity(StrEnum):
    NONE = "No, I am not impacted"
    LITTLE = "Yes, a little. It affects me for the duration of the effect"
    SOMEWHAT = "Yes, somewhat. It affects me for the duration of the effect"
    SIGNIFICANTLY = (
        "Yes, significantly. It affects me beyond the duration of the effect"
    )


class PreviousScreenBan(StrEnum):
    NO = "No, I did not activate it"
    YES = "Yes, I activated it"
    CHANGED = "I frequently changed the option (I would appreciate if you shared why!)"


def parse_previous_screen_ban(ban: str) -> PreviousScreenBan | None:
    if ban == "I didn't use Sendou.ink when the previous option existed":
        return None
    else:
        return PreviousScreenBan(ban)


class CurrentScreenBan(StrEnum):
    NO = "No"
    YES = "Yes"
    UNDECIDED = "Undecided"


def parse_current_screen_ban(ban: str) -> CurrentScreenBan | None:
    if ban == "I don't use Sendou.ink currently":
        return None
    else:
        return CurrentScreenBan(ban)


class FairnessImpact(StrEnum):
    MUCH_LESS = "Much less fair"
    LESS = "Slightly less fair"
    SAME = "About as fair as before"
    MORE = "Slightly more fair"
    MUCH_MORE = "Much more fair"


class AccessibilityImpact(StrEnum):
    MUCH_LESS = "Much less accessible"
    LESS = "Slightly less accessible"
    SAME = "About as accessible as before"
    MORE = "Slightly more accessible"
    MUCH_MORE = "Much more accessible"


Response = TypedDict(
    "Response",
    {
        "sensitive": ScreenSensitivity,
        "opinion": list[str],
        "previously_banned": PreviousScreenBan | None,
        "previously_banned_explanation": str | None,
        "currently_banned": CurrentScreenBan | None,
        "currently_banned_explanation": str | None,
        "fairness_impact": FairnessImpact | None,
        "accessibility_impact": AccessibilityImpact | None,
        "further_comments": str | None,
        "can_quote": bool,
    },
)


FilterFunction = Callable[[Response], bool]


def parse_response(res: dict[str, str]) -> Response:
    return {
        "sensitive": ScreenSensitivity(res["question-id-2"]),
        "opinion": res["question-id-4"].split("; "),
        "previously_banned": parse_previous_screen_ban(res["question-id-9"]),
        "previously_banned_explanation": res["question-id-10"] or None,
        "currently_banned": parse_current_screen_ban(res["question-id-6"]),
        "currently_banned_explanation": res["question-id-7"] or None,
        "fairness_impact": None
            if res["question-id-8"] == "I have no opinion on this"
            else FairnessImpact(res["question-id-8"]),
        "accessibility_impact": None
            if res["question-id-12"] == "I have no opinion on this"
            else AccessibilityImpact(res["question-id-12"]),
        "further_comments": res["question-id-13"] or None,
        "can_quote": res["question-id-14"] == "Yes, this is ok.",
    }


def load_data() -> list[Response]:
    with open(FILENAME) as f:
        # Intentionally discard first line
        _ = f.readline()
        return [parse_response(res) for res in csv.DictReader(f)]


def is_screen_sensitive(res: Response):
    # Broad yes, any level of sensitivity is considered to be sensitive.
    # The overlap between finding it distracting and being sensitive to it is
    # very broad, as is discussed in the essay.
    return res["sensitive"] != ScreenSensitivity.NONE


def calculate_numeric_statistics(data: list[Response]):
    ...



if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    data = load_data()
    calculate_numeric_statistics(data)
