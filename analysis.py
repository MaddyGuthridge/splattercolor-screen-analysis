"""
Splattercolor Screen Data Analysis
==================================

This is a quick program to do basic data analysis on the survey responses.
"""

import csv
from collections.abc import Callable
from pathlib import Path
from typing import TypedDict, cast

from matplotlib.axes import Axes
from matplotlib.axis import Axis
import matplotlib.pyplot as plt

FILENAME = "in/census_data.csv"


Response = TypedDict(
    "Response",
    {
        "Do you have a disability?": str,
        "Are you neurodivergent?": str,
        "Are you sensitive to the visual or audio effects of Splattercolor Screen?": str,
        "When playing in a tournament, would you ever request to play without Splattercolor Screen?": str,
        "If you received a division in the most recent season of LUTI, what is it? ": str,
        "Are you currently on a Splatoon Team?": str,
        "If you've reached X Rank, what is your highest power?": str,
    },
)


FilterFunction = Callable[[Response], bool]


SCREEN_SENSITIVITIES = [
    "No",
    "Yes, but only a little",
    "Yes, it impacts me mildly",
    "Yes, it significantly impacts me",
]


def negate(filter: FilterFunction) -> FilterFunction:
    def inner(res: Response):
        return not filter(res)

    return inner


def any_of(*filters: FilterFunction) -> FilterFunction:
    def inner(res: Response):
        for f in filters:
            if f(res):
                return True

        return False

    return inner


def all_of(*filters: FilterFunction) -> FilterFunction:
    def inner(res: Response):
        for f in filters:
            if not f(res):
                return False

        return True

    return inner


def load_data() -> list[Response]:
    with open(FILENAME) as f:
        return list(csv.DictReader(f))  # pyright: ignore[reportReturnType]


def is_screen_sensitive(res: Response):
    # Broad yes, any level of sensitivity is considered to be sensitive.
    # The overlap between finding it distracting and being sensitive to it is
    # very broad, as is discussed in the essay.
    match res[
        "Are you sensitive to the visual or audio effects of Splattercolor Screen?"
    ]:
        case "No":
            return False
        case "Yes, but only a little":
            return True
        case "Yes, it impacts me mildly":
            return True
        case "Yes, it significantly impacts me":
            return True
        case _:
            return False


def is_very_screen_sensitive(res: Response):
    return (
        res["Are you sensitive to the visual or audio effects of Splattercolor Screen?"]
        == "Yes, it significantly impacts me"
    )


def is_disabled(res: Response):
    """
    Is this user disabled?
    """
    disabilities = [
        "mental or intellectual disability",
        "physical or sensory disability",
        # Yes, this typo was in the survey
        "chronic ilness",
        "chronic illness",
        # These ones are user-submitted. Basically, I read through the remaining
        # "other" options, and added anything that I consider to be a
        # disability that may affect how the player interacts with screen.
        "colorblind",
        "color vision deficiency",
        "epilepsy",
        "conductive hearing loss",
        "minus eyes",
        "lazy eye",
        "neurodevelopmental disorder",
        "ehler-danlos syndrome",
        "tourette",
        "diabetes",
        "learning disabilities",
    ]

    # Note that I am counting conditions considered to be "neurodiversity"
    # separately, as there is a separate question for that. I understand that
    # these conditions are considered to be disabilities by some people
    # (including me), but for the purposes of understanding the impact of
    # Splattercolor Screen, counting them separately makes more sense to me.
    # There were a significant number of responses from neurodivergent folks
    # where they stated that they were unsure whether to say "yes" because of
    # the neurodiversity follow-up question.
    neurodivergences = [
        "adhd",
        "add",
        "asd",
        "autism",
        "anxiety",
        "neurodivergent",
        "bipolar",
        "dyslexia",
    ]

    has_disability = res["Do you have a disability?"].lower().strip()

    for disability in disabilities:
        # This field allows free-form input, and multiple selections, so I am doing
        # simple string contains checks
        if disability in has_disability:
            return True

    # For simplicity, let's count "Unsure" as "No"
    if has_disability == "unsure":
        return False

    # Empty string = no options selected
    if has_disability in ["", "no", "nope", "none", "n/a", "nothing", "no disability"]:
        return False

    # Counting neurodivergence separately
    for neurodivergence in neurodivergences:
        if neurodivergence in has_disability:
            return False

    # We don't recognise this option!
    # When I was first analysing the data, I printed out all the unrecognised
    # values. I added all inputs that included a disability to the list above.
    # print(has_disability)
    return False


def is_neurodivergent(res: Response):
    return res["Are you neurodivergent?"] == "Yes"


def would_ban_screen(res: Response):
    return (
        res[
            "When playing in a tournament, would you ever request to play without Splattercolor Screen?"
        ]
        == "Yes"
    )


def normalise_luti_division(res: Response) -> int | None:
    match res["If you received a division in the most recent season of LUTI, what is it? "]:
        case "":
            return None
        case "X":
            return 0
        case div:
            return int(div)


def calculate_numeric_statistics(data: list[Response]):
    print(f"responses: {len(data)}")
    screen_sensitive_players = list(filter(is_screen_sensitive, data))
    print(f"screen-sensitive players: {len(screen_sensitive_players)}")
    very_screen_sensitive_players = list(filter(is_very_screen_sensitive, data))
    print(f"very screen-sensitive players: {len(very_screen_sensitive_players)}")

    disabled_players = list(filter(is_disabled, data))
    print(f"disabled players: {len(disabled_players)}")

    neurodivergent_players = list(filter(is_neurodivergent, data))
    print(f"neurodivergent players: {len(neurodivergent_players)}")

    disabled_screen_sensitive_players = list(
        filter(is_disabled, screen_sensitive_players)
    )
    print(
        f"screen-sensitive disabled players: {len(disabled_screen_sensitive_players)}"
    )
    neurodivergent_screen_sensitive_players = list(
        filter(is_neurodivergent, screen_sensitive_players)
    )
    print(
        f"screen-sensitive neurodivergent players: {len(neurodivergent_screen_sensitive_players)}"
    )

    screen_banners = list(filter(would_ban_screen, data))
    screen_accepters = list(filter(negate(would_ban_screen), data))
    print(f"players who would ban screen: {len(screen_banners)}")

    # Disability and screen bans
    # ==========================
    print()
    disabled_screen_banners = list(filter(is_disabled, screen_banners))
    print(f"disabled players who would ban screen: {len(disabled_screen_banners)}")
    neurodivergent_screen_banners = list(filter(is_neurodivergent, screen_banners))
    print(
        f"neurodivergent players who would ban screen: {len(neurodivergent_screen_banners)}"
    )
    disabled_or_neurodivergent_screen_banners = list(
        filter(any_of(is_disabled, is_neurodivergent), screen_banners)
    )
    print(
        f"disabled or neurodivergent players who would ban screen: {len(disabled_or_neurodivergent_screen_banners)}"
    )

    # Screen sensitivity and screen bans
    # ==================================
    print()
    screen_sensitive_screen_banners = list(filter(is_screen_sensitive, screen_banners))
    print(
        f"screen-sensitive players who would ban screen: {len(screen_sensitive_screen_banners)}"
    )
    screen_sensitive_screen_accepters = list(
        filter(is_screen_sensitive, screen_accepters)
    )
    print(
        f"screen-sensitive players who would not ban screen: {len(screen_sensitive_screen_accepters)}"
    )
    very_screen_sensitive_screen_banners = list(
        filter(is_very_screen_sensitive, screen_banners)
    )
    print(
        f"very screen-sensitive players who would ban screen: {len(very_screen_sensitive_screen_banners)}"
    )
    screen_insensitive_screen_banners = list(filter(negate(is_screen_sensitive), screen_banners))
    print(
        f"screen-insensitive players who would ban screen: {len(screen_insensitive_screen_banners)}"
    )

    # Players who reported competitive rankings
    x_players = list(filter(
        lambda res: res["If you've reached X Rank, what is your highest power?"] != "", 
        data,
    ))
    print(f"X Rank players: {len(x_players)}")
    luti_players = list(filter(
        lambda res: res["If you received a division in the most recent season of LUTI, what is it? "] != "",
        data,
    ))
    print(f"LUTI players: {len(luti_players)}")
    very_screen_sensitive_luti_players = list(filter(is_very_screen_sensitive, luti_players))
    print(f"LUTI players who are very sensitive to Screen: {len(very_screen_sensitive_luti_players)}")

def plot_screen_sensitivity_pie(ax: Axes, data: list[Response], colors: list[str]):
    values = [
        len(list(filter(
            lambda res: res["Are you sensitive to the visual or audio effects of Splattercolor Screen?"]
                        == sensitivity,
            data,
        )))
        for sensitivity in SCREEN_SENSITIVITIES
    ]

    ax.pie(
        values,
        labels=SCREEN_SENSITIVITIES,
        labeldistance=None,
        # Explode "No" (makes it look like the "Yes" responses are exploded together)
        explode=(0.03, 0, 0, 0),
        startangle=90,
        autopct='%1.1f%%',
        colors=colors,
    )


def plot_screen_sensitivity_breakdown(data: list[Response]):
    disabled_players = list(filter(is_disabled, data))
    neurodivergent_players = list(filter(is_neurodivergent, data))

    colors = ['#ACF', '#FD6', '#F88', '#D6F']

    fig, ax = plt.subplots(1, 3, figsize=(12, 5))
    fig.suptitle("Are you sensitive to the visual or audio effects of Splattercolor Screen?", fontsize="xx-large")
    ax[0].set_title("Primary playerbase")
    plot_screen_sensitivity_pie(ax[0], data, colors)
    ax[1].set_title("Neurodivergent players")
    plot_screen_sensitivity_pie(ax[1], neurodivergent_players, colors)
    ax[2].set_title("Disabled players")
    plot_screen_sensitivity_pie(ax[2], disabled_players, colors)

    # Shared legend
    # https://pythonguides.com/matplotlib-multiple-pie-charts/
    fig.legend(
        SCREEN_SENSITIVITIES,
        loc="outside lower center",
        ncols=4,
        frameon=False,
    )

    fig.savefig("out/screen_sensitivity_breakdown.png")


def plot_xrank_vs_screen_sensitivity(data: list[Response]):
    matrix = [
        [
            float(res["If you've reached X Rank, what is your highest power?"])
            for res in data
            if res[
                "Are you sensitive to the visual or audio effects of Splattercolor Screen?"
            ]
            == sensitivity
            # Remove blank responses
            and res["If you've reached X Rank, what is your highest power?"].isnumeric()
        ]
        for sensitivity in SCREEN_SENSITIVITIES
    ]

    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_title("X Rank Power by Splattercolor Screen Sensitivity", fontsize="xx-large")
    ax.boxplot(matrix, sym="", tick_labels=SCREEN_SENSITIVITIES)
    ax.grid(axis="y")
    ax.set_ylabel("Highest X Rank Power")
    ax.set_xlabel("Sensitivity to Splattercolor Screen", fontsize="large")
    fig.savefig("out/xrank_vs_screen_sensitivity.png")


def plot_luti_vs_screen_sensitivity(data: list[Response]):
    matrix = [
        [
            # Ugly type cast. We know that this is a valid int as we removed
            # blank responses.
            # We subtract from 10 to ensure that highest-level players are
            # placed at the top of the chart.
            10 - cast(int, normalise_luti_division(res))
            for res in data
            if res[
                "Are you sensitive to the visual or audio effects of Splattercolor Screen?"
            ]
            == sensitivity
            # Remove blank responses
            and normalise_luti_division(res) is not None
        ]
        for sensitivity in SCREEN_SENSITIVITIES
    ]

    divisions_numeric = range(0, 11)
    divisions_label = [str(10 - n) if n != 10 else "X" for n in divisions_numeric]

    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_title("LUTI Division by Splattercolor Screen Sensitivity", fontsize="xx-large")
    ax.violinplot(matrix)
    ax.grid(axis="y")
    ax.set_ylabel("Luti division (higher is better)")
    ax.set_xlabel("Sensitivity to Splattercolor Screen", fontsize="large")

    ax.set_yticks(divisions_numeric)
    ax.set_yticklabels(divisions_label)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(SCREEN_SENSITIVITIES)

    fig.savefig("out/luti_vs_screen_sensitivity.png")


if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    data = load_data()
    calculate_numeric_statistics(data)
    plot_screen_sensitivity_breakdown(data)
    plot_xrank_vs_screen_sensitivity(data)
    plot_luti_vs_screen_sensitivity(data)
