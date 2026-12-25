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

import colors
import matplotlib.pyplot as plt
import pyhtml as p
from util import complement, has_reported

FILENAME = "in/splattercolor.csv"


SCREEN_OPINIONS = [
    "Unique",
    "Annoying",
    "Disruptive",
    "Strategically interesting",
    "Infuriating to play against (when someone on the other team is using it)",
    "Easy",
    "Infuriating to play with (when someone on your team is using it)",
    "Thematically resonant, as in it fits with the design of Splatoon overall",
    "Boring",
    "Fun to play with (when someone on your team is using it)",
    "Punishing (as in it unfairly impacts all players who are hit by it)",
    "Fun to play against (when someone on the other team is using it)",
    "Powerful",
    "Underpowered",
    "Overtuned (as in needlessly powerful)",
    "Mechanically deep",
    "Demanding a high level of skill",
]

SCREEN_OPINIONS_LABELS = {
    "Annoying": "Annoying",
    "Boring": "Boring",
    "Demanding a high level of skill": "Demanding a high level of skill",
    "Disruptive": "Disruptive",
    "Easy": "Easy",
    "Fun to play against (when someone on the other team is using it)": "Fun to play against",
    "Fun to play with (when someone on your team is using it)": "Fun to play with",
    "Infuriating to play against (when someone on the other team is using it)": "Infuriating to play against",
    "Infuriating to play with (when someone on your team is using it)": "Infuriating to play with",
    "Mechanically deep": "Mechanically deep",
    "Overtuned (as in needlessly powerful)": "Overtuned",
    "Punishing (as in it unfairly impacts all players who are hit by it)": "Punishing",
    "Powerful": "Powerful",
    "Strategically interesting": "Strategically interesting",
    "Thematically resonant, as in it fits with the design of Splatoon overall": "Thematically resonant",
    "Underpowered": "Underpowered",
    "Unique": "Unique",
}


class ScreenSensitivity(StrEnum):
    NONE = "No, I am not impacted"
    LITTLE = "Yes, a little. It affects me for the duration of the effect"
    SOMEWHAT = "Yes, somewhat. It affects me for the duration of the effect"
    SIGNIFICANT = "Yes, significantly. It affects me beyond the duration of the effect"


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
        "opinions": list[str],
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
        "opinions": res["question-id-4"].split("; "),
        "previously_banned": parse_previous_screen_ban(res["question-id-9"]),
        "previously_banned_explanation": res["question-id-10"] or None,
        "currently_banned": parse_current_screen_ban(res["question-id-6"]),
        "currently_banned_explanation": res["question-id-7"] or None,
        "fairness_impact": (
            None
            if res["question-id-8"] == "I have no opinion on this"
            else FairnessImpact(res["question-id-8"])
        ),
        "accessibility_impact": (
            None
            if res["question-id-12"] == "I have no opinion on this"
            else AccessibilityImpact(res["question-id-12"])
        ),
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


def screen_sensitivity_breakdown(data: list[Response]):
    """
    How do respondents report their sensitivity to Screen.
    """
    theme = [
        colors.SENSITIVITY["no"],
        colors.SENSITIVITY["little"],
        colors.SENSITIVITY["mild"],
        colors.SENSITIVITY["significant"],
    ]

    fig, ax = plt.subplots(figsize=(9, 5))
    values = [
        len(
            list(
                filter(
                    lambda res: res["sensitive"] == sensitivity,
                    data,
                )
            )
        )
        for sensitivity in ScreenSensitivity
    ]

    fig.suptitle(
        "Are you sensitive to the visual or audio effects of Splattercolor Screen?",
        fontsize="xx-large",
    )

    ax.pie(
        values,
        labels=[*ScreenSensitivity],
        labeldistance=None,
        pctdistance=1.15,
        # Explode "No" (makes it look like the "Yes" responses are exploded together)
        explode=(0.03, 0, 0, 0),
        startangle=90,
        autopct="%1.1f%%",
        colors=theme,
    )

    fig.legend(
        ScreenSensitivity,
        loc="outside lower center",
        ncols=1,
        frameon=False,
    )
    fig.savefig("out/screen_sensitivity_breakdown_maddy.png")


def ban_stat_changes(data: list[Response]):
    """
    How did the rates of banning change in response to the Sendou.ink redo of
    the setting?
    """
    reported_prev_banned = list(filter(has_reported("previously_banned"), data))
    prev_banned = list(
        filter(lambda res: res["previously_banned"] == PreviousScreenBan.YES, data)
    )
    fraction_prev_banned = len(prev_banned) / len(reported_prev_banned)
    print(
        "Players who reported previously banning the special:",
        fraction_prev_banned,
    )
    reported_curr_banned = list(filter(has_reported("currently_banned"), data))
    curr_banned = list(
        filter(lambda res: res["currently_banned"] == CurrentScreenBan.YES, data)
    )
    fraction_curr_banned = len(curr_banned) / len(reported_curr_banned)
    print(
        "Players who reported currently banning the special:",
        fraction_curr_banned,
    )

    sensitive_reported_prev_banned = list(
        filter(is_screen_sensitive, reported_prev_banned)
    )
    sensitive_and_prev_banned = list(
        filter(
            lambda res: res["previously_banned"] == PreviousScreenBan.YES,
            sensitive_reported_prev_banned,
        )
    )
    fraction_prev_banned_sensitive = len(sensitive_and_prev_banned) / len(
        sensitive_reported_prev_banned
    )
    print(
        "Screen-sensitive players who reported previously banning the special:",
        fraction_prev_banned_sensitive,
    )
    sensitive_reported_curr_banned = list(
        filter(is_screen_sensitive, reported_curr_banned)
    )
    sensitive_and_curr_banned = list(
        filter(
            lambda res: res["currently_banned"] == CurrentScreenBan.YES,
            sensitive_reported_curr_banned,
        )
    )
    fraction_curr_banned_sensitive = len(sensitive_and_curr_banned) / len(
        sensitive_reported_curr_banned
    )
    print(
        "Screen-sensitive players who reported currently banning the special:",
        fraction_curr_banned_sensitive,
    )

    insensitive_reported_prev_banned = list(
        filter(complement(is_screen_sensitive), reported_prev_banned)
    )
    insensitive_and_prev_banned = list(
        filter(
            lambda res: res["previously_banned"] == PreviousScreenBan.YES,
            insensitive_reported_prev_banned,
        )
    )
    fraction_prev_banned_insensitive = len(insensitive_and_prev_banned) / len(
        insensitive_reported_prev_banned
    )
    print(
        "Screen-insensitive players who reported previously banning the special:",
        fraction_prev_banned_insensitive,
    )
    insensitive_reported_curr_banned = list(
        filter(complement(is_screen_sensitive), reported_curr_banned)
    )
    insensitive_and_curr_banned = list(
        filter(
            lambda res: res["currently_banned"] == CurrentScreenBan.YES,
            insensitive_reported_curr_banned,
        )
    )
    fraction_curr_banned_insensitive = len(insensitive_and_curr_banned) / len(
        insensitive_reported_curr_banned
    )
    print(
        "Screen-insensitive players who reported currently banning the special:",
        fraction_curr_banned_insensitive,
    )

    # Let's plot it too

    plot_input = {
        "Demographics": [
            "All respondents",
            "Screen-sensitive players",
            "Screen-insensitive players",
        ],
        "Before": [
            fraction_prev_banned * 100,
            fraction_prev_banned_sensitive * 100,
            fraction_prev_banned_insensitive * 100,
        ],
        "After": [
            fraction_curr_banned * 100,
            fraction_curr_banned_sensitive * 100,
            fraction_curr_banned_insensitive * 100,
        ],
    }
    y_range = range(len(plot_input["Demographics"]))

    fig, ax = plt.subplots(figsize=(8, 3), layout="constrained")

    ax.invert_yaxis()

    ax.hlines(
        y=y_range,
        xmin=[v for v in plot_input["Before"]],
        xmax=[v for v in plot_input["After"]],
        linewidth=2.5,
        color="#ACF",
        zorder=1,
    )

    ax.scatter(
        [v for v in plot_input["Before"]],
        y_range,
        color="#F88",
        s=100,
        label="Before",
        zorder=0,
    )
    ax.scatter(
        [v for v in plot_input["After"]],
        y_range,
        color="#ACF",
        s=100,
        label="After",
        zorder=2,
    )

    ax.set_yticks(y_range)
    ax.set_yticklabels(plot_input["Demographics"])
    ax.grid(axis="x")

    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 10))
    ax.set_xlabel("% Players who intended to ban Screen", fontsize=11)

    ax.set_title("Change in Sendou.ink Screen ban utilisation", fontsize="xx-large")
    fig.legend(loc="outside lower center", ncol=3)
    fig.savefig("out/sendou_ban_changes.png")

    # And some HTML
    print("\nSendou ban changes HTML\n\n")
    print(
        p.table(
            p.thead(
                p.tr(
                    p.th(),
                    *[p.th(scope="col")(demographic) for demographic in plot_input["Demographics"]],
                )
            ),
            p.tbody(
                p.tr(
                    p.th(scope="row")("Before"),
                    *[
                        p.td(f"{v:.1f}%")
                        for v in plot_input["Before"]
                    ],
                ),
                p.tr(
                    p.th(scope="row")("After"),
                    *[
                        p.td(f"{v:.1f}%")
                        for v in plot_input["After"]
                    ],
                ),
            )
        )
    )


def plot_opinions(data: list[Response]):
    screen_sensitive_players = list(filter(is_screen_sensitive, data))
    screen_insensitive_players = list(filter(complement(is_screen_sensitive), data))

    def percentages(data: list[Response]):
        sample_size = len(data)
        return [
            len(list(filter(lambda res: opinion in res["opinions"], data)))
            / sample_size
            * 100
            for opinion in SCREEN_OPINIONS
        ]

    values = {
        "All respondents": percentages(data),
        "Screen-sensitive players": percentages(screen_sensitive_players),
        "Screen-insensitive players": percentages(screen_insensitive_players),
    }

    theme = [
        colors.SENSITIVITY_DARK["all"],
        colors.SENSITIVITY_DARK["significant"],
        colors.SENSITIVITY_DARK["no"],
    ]

    fig, ax = plt.subplots(layout="constrained", figsize=(12, 9))

    # Stop it from plotting upside down!
    ax.invert_yaxis()

    ax.grouped_bar(
        values,
        tick_labels=[SCREEN_OPINIONS_LABELS[opinion] for opinion in SCREEN_OPINIONS],
        orientation="horizontal",
        group_spacing=2,
        colors=theme,
    )

    ax.set_title("Opinions on Splattercolor Screen", fontsize="xx-large")
    ax.set_xlabel("Frequency chosen %")
    ax.legend(loc="upper center", ncols=3)
    ax.set_xlim(0, 100)
    ax.grid(axis="x")

    fig.savefig("out/screen_opinions.png")

    # And some HTML
    print("\nSplattercolor Screen opinions HTML\n\n")
    print(
        p.table(
            p.thead(
                p.tr(
                    p.th(),
                    *[p.th(scope="col")(demographic) for demographic in values],
                )
            ),
            p.tbody(
                [
                    p.tr(
                        p.th(scope="row")(SCREEN_OPINIONS_LABELS[opinion]),
                        p.td(f"{all:.1f}%"),
                        p.td(f"{yes:.1f}%"),
                        p.td(f"{no:.1f}%"),
                    )
                    for opinion, all, yes, no in zip(
                        SCREEN_OPINIONS,
                        values["All respondents"],
                        values["Screen-sensitive players"],
                        values["Screen-insensitive players"],
                    )
                ]
            )
        )
    )


def plot_change_impact(
    data: list[Response], metric: str, key: str, category: type[StrEnum]
):
    opinion_havers = list(filter(has_reported(key), data))
    screen_sensitive_players = list(filter(is_screen_sensitive, opinion_havers))
    screen_insensitive_players = list(
        filter(complement(is_screen_sensitive), opinion_havers)
    )

    theme = [
        colors.CHANGE_IMPACT["much_less"],
        colors.CHANGE_IMPACT["less"],
        colors.CHANGE_IMPACT["same"],
        colors.CHANGE_IMPACT["more"],
        colors.CHANGE_IMPACT["much_more"],
    ]

    demographics = {
        "All respondents": opinion_havers,
        "Screen-sensitive players": screen_sensitive_players,
        "Screen-insensitive players": screen_insensitive_players,
    }

    def get_breakdown(evaluation: str):
        return [
            len(list(filter(lambda res: res[key] == evaluation, demographic)))
            / len(demographic)
            * 100
            for demographic in demographics.values()
        ]

    values = {variant.name: get_breakdown(variant.value) for variant in category}

    fig, ax = plt.subplots(layout="constrained", figsize=(8, 4))
    ax.yaxis.set_inverted(True)
    ax.grid(axis="x")

    # How far across do we need to move each bar
    accumulators = [0.0 for _ in demographics]

    for (group, responses), color in zip(values.items(), theme):
        ax.barh(
            list(demographics.keys()),
            responses,
            height=0.5,
            label=category[group],
            left=accumulators,
            color=color,
        )
        for i, value in enumerate(responses):
            accumulators[i] += value

    ax.set_title(
        f"Screen ban changes impact on {metric}",
        fontsize="xx-large",
    )
    fig.legend(loc="outside lower center", ncol=3)

    fig.savefig(f"out/{key}.png")

    # HTML

    print(f"\nImpact on {metric} HTML\n\n")

    print(
        p.table(
            p.thead(
                p.tr(p.th(), *[p.th(scope="col")(demographic) for demographic in demographics]),
            ),
            p.tbody(
                p.tr(
                    p.ElementGroup(
                        p.th(scope="row")(category[opinion]),
                        (p.td(f"{value:.1f}%") for value in values)
                    )
                )
                for opinion, values in values.items()
            )
        )
    )


if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    data = load_data()
    print("Number of submissions:", len(data))
    screen_sensitivity_breakdown(data)
    ban_stat_changes(data)
    plot_opinions(data)
    plot_change_impact(data, "fairness", "fairness_impact", FairnessImpact)
    plot_change_impact(
        data, "accessibility", "accessibility_impact", AccessibilityImpact
    )
