"""
Community Census Data Analysis
==============================

This is a quick program to do basic data analysis on the community census
responses.
"""

import csv
from enum import StrEnum
from itertools import batched
from pathlib import Path
import statistics
from typing import TypedDict, cast

import colors
import matplotlib.pyplot as plt
import pyhtml as p
from matplotlib.axes import Axes
from util import complement, has_reported, highest_non_outlier, intersection, lowest_non_outlier, union

FILENAME = "in/census_data.csv"


class ScreenSensitivity(StrEnum):
    NONE = "No"
    LITTLE = "Yes, but only a little"
    MILD = "Yes, it impacts me mildly"
    SIGNIFICANT = "Yes, it significantly impacts me"


RawResponse = TypedDict(
    "RawResponse",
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


Response = TypedDict(
    "Response",
    {
        "disabled": bool,
        "neurodiverse": bool | None,
        "sensitive": ScreenSensitivity | None,
        "would_ban": bool | None,
        "luti_div": str | None,
        "x_power": float | None,
    },
)


def response_is_blank(res: RawResponse) -> bool:
    return all(v == "" for v in res.values())


def parse_disabled(input: str) -> bool:
    """
    Is this user disabled?
    """

    # Note: the survey did not have a "no" option, so many users who were not
    # disabled just left the question blank. As such, we are treating an empty
    # response as a "No, I am not disabled"
    if input == "":
        return False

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

    has_disability = input.lower().strip()

    for disability in disabilities:
        # This field allows free-form input, and multiple selections, so I am doing
        # simple string contains checks
        if disability in has_disability:
            return True

    # For simplicity, let's count "Unsure" as "No"
    if has_disability == "unsure":
        return False

    # Empty string = no options selected
    if has_disability in ["no", "nope", "none", "n/a", "nothing", "no disability"]:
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


def parse_neurodiverse(input: str) -> bool | None:
    match input:
        case "Yes":
            return True
        case "No":
            return False
        case "Unsure":
            return None
        case "":
            return None
        case _:
            raise ValueError(input)


def parse_would_ban(input: str) -> bool | None:
    match input:
        case "Yes":
            return True
        case "No":
            return False
        case "":
            return None
        case _:
            raise ValueError(input)


def parse_res(res: RawResponse) -> Response:
    sensitive = res[
        "Are you sensitive to the visual or audio effects of Splattercolor Screen?"
    ]
    would_ban = res[
        "When playing in a tournament, would you ever request to play without Splattercolor Screen?"
    ]
    luti_div = res[
        "If you received a division in the most recent season of LUTI, what is it? "
    ]
    x_power = res["If you've reached X Rank, what is your highest power?"]
    return {
        "disabled": parse_disabled(res["Do you have a disability?"]),
        "neurodiverse": parse_neurodiverse(res["Are you neurodivergent?"]),
        "sensitive": ScreenSensitivity(sensitive) if sensitive != "" else None,
        "would_ban": parse_would_ban(would_ban),
        "luti_div": luti_div or None,
        "x_power": float(x_power) if x_power != "" else None,
    }


def load_data() -> list[Response]:
    with open(FILENAME) as f:
        return [
            parse_res(res)  # pyright: ignore[reportArgumentType]
            for res in csv.DictReader(f)
            if not response_is_blank(res)  # pyright: ignore[reportArgumentType]
        ]


def is_screen_sensitive(res: Response):
    # Broad yes, any level of sensitivity is considered to be sensitive.
    # The overlap between finding it distracting and being sensitive to it is
    # very broad, as is discussed in the essay.
    match res["sensitive"]:
        case None | ScreenSensitivity.NONE:
            return False
        case _:
            return True


def normalise_luti_division(res: Response) -> int | None:
    match res["luti_div"]:
        case None:
            return None
        case "X":
            return 0
        case div:
            return int(div)


def completion_stats(data: list[Response]):
    print("Completion statistics:")
    print("======================")
    sample_size = len(data)
    print("Number of non-empty responses:", sample_size)
    print(
        "Reported disability status:",
        len(list(filter(has_reported("disabled"), data))) / sample_size,
    )
    print(
        "Reported neurodivergence status:",
        len(list(filter(has_reported("neurodiverse"), data))) / sample_size,
    )
    print(
        "Reported Screen sensitivity:",
        len(list(filter(has_reported("sensitive"), data))) / sample_size,
    )
    print(
        "Reported would ban Screen:",
        len(list(filter(has_reported("would_ban"), data))) / sample_size,
    )


def diversity_stats(data: list[Response]):
    reported_screen_sensitivity = list(filter(has_reported("sensitive"), data))
    reported_neurodiversity = list(filter(has_reported("neurodiverse"), data))
    reported_neurodiversity_and_screen_sensitivity = list(
        filter(has_reported("sensitive", "neurodiverse"), data)
    )

    print()
    print("Diversity stats:")
    print("================")

    screen_sensitive_players = list(
        filter(is_screen_sensitive, reported_screen_sensitivity)
    )
    print(
        "screen-sensitive players:",
        len(screen_sensitive_players) / len(reported_screen_sensitivity),
    )
    very_screen_sensitive_players = list(
        filter(
            lambda res: res["sensitive"] == ScreenSensitivity.SIGNIFICANT,
            reported_screen_sensitivity,
        )
    )
    print(
        "very screen-sensitive players:",
        len(very_screen_sensitive_players) / len(reported_screen_sensitivity),
    )

    disabled_players = list(filter(lambda res: res["disabled"], data))
    print("disabled players:", len(disabled_players) / len(data))

    neurodivergent_players = list(
        filter(lambda res: res["neurodiverse"], reported_neurodiversity)
    )
    print(
        "neurodivergent players:",
        len(neurodivergent_players) / len(reported_neurodiversity),
    )

    disabled_screen_sensitive_players = list(
        filter(is_screen_sensitive, disabled_players)
    )
    print(
        "screen-sensitive disabled players:",
        len(disabled_screen_sensitive_players) / len(disabled_players),
    )
    neurodivergent_screen_sensitive_players = list(
        filter(is_screen_sensitive, neurodivergent_players)
    )
    print(
        "screen-sensitive neurodivergent players:",
        len(neurodivergent_screen_sensitive_players) / len(neurodivergent_players),
    )


def screen_ban_statistics(data: list[Response]):
    print()
    print("Screen ban stats:")
    print("=================")

    reported_would_ban = list(filter(has_reported("would_ban"), data))

    and_reported_screen_sensitivity = list(
        filter(has_reported("sensitive"), reported_would_ban)
    )
    and_reported_neurodiversity = list(
        filter(has_reported("neurodiverse"), reported_would_ban)
    )
    neurodivergent_players = list(
        filter(lambda res: res["neurodiverse"], and_reported_neurodiversity)
    )
    disabled_players = list(filter(lambda res: res["disabled"], reported_would_ban))
    disabled_or_neurodivergent_players = list(
        filter(
            # Damn it Python, why can't you figure out the typevars :sob:
            union(lambda res: res["neurodiverse"], lambda res: res["disabled"]),  # pyright: ignore[reportIndexIssue]
            and_reported_neurodiversity,
        )
    )
    screen_sensitive_players = list(
        filter(is_screen_sensitive, and_reported_screen_sensitivity)
    )
    very_screen_sensitive_players = list(
        filter(
            lambda res: res["sensitive"] == ScreenSensitivity.SIGNIFICANT,
            and_reported_screen_sensitivity,
        )
    )

    screen_banners = list(
        filter(lambda res: res["would_ban"] is True, reported_would_ban)
    )
    print(
        "players who would ban screen:",
        len(screen_banners) / len(reported_would_ban),
    )

    # Disability and screen bans
    # ==========================
    print()
    disabled_screen_banners = list(filter(lambda res: res["disabled"], screen_banners))
    print(
        "disabled players who would ban screen:",
        len(disabled_screen_banners) / len(disabled_players),
    )

    neurodivergent_screen_banners = list(
        filter(
            intersection(lambda res: res["neurodiverse"], lambda res: res["would_ban"]),  # pyright: ignore[reportIndexIssue]
            and_reported_neurodiversity,
        )
    )
    print(
        "neurodivergent players who would ban screen:",
        len(neurodivergent_screen_banners) / len(neurodivergent_players),
    )

    disabled_or_neurodivergent_screen_banners = list(
        filter(lambda res: res["would_ban"], disabled_or_neurodivergent_players)
    )
    print(
        "disabled or neurodivergent players who would ban screen:",
        len(disabled_or_neurodivergent_screen_banners)
        / len(disabled_or_neurodivergent_players),
    )

    # Screen sensitivity and screen bans
    # ==================================
    print()
    screen_sensitive_screen_banners = list(
        filter(lambda res: res["would_ban"], screen_sensitive_players)
    )
    print(
        "screen-sensitive players who would ban screen:",
        len(screen_sensitive_screen_banners) / len(screen_sensitive_players),
    )
    very_screen_sensitive_screen_banners = list(
        filter(lambda res: res["would_ban"], very_screen_sensitive_players)
    )
    print(
        "very screen-sensitive players who would ban screen:",
        len(very_screen_sensitive_screen_banners) / len(very_screen_sensitive_players),
    )
    screen_insensitive_players = list(
        filter(complement(is_screen_sensitive), and_reported_screen_sensitivity)
    )
    screen_insensitive_screen_banners = list(
        filter(lambda res: res["would_ban"], screen_insensitive_players)
    )
    print(
        "screen-insensitive players who would ban screen:",
        len(screen_insensitive_screen_banners) / len(screen_insensitive_players),
    )
    print(
        "screen banners who are screen-insensitive:",
        len(screen_insensitive_screen_banners) / len(screen_banners),
    )


def competitive_rank_statistics(data: list[Response]):
    print()
    print("Competitive rank statistics:")
    print("============================")
    # Players who reported competitive rankings
    x_players = list(
        filter(
            lambda res: res["x_power"] is not None,
            data,
        )
    )
    print(f"Number of X Rank players: {len(x_players)}")
    luti_players = list(
        filter(
            lambda res: res["luti_div"] is not None,
            data,
        )
    )
    print(f"Number of LUTI players: {len(luti_players)}")
    very_screen_sensitive_luti_players = list(
        filter(
            lambda res: res["sensitive"] == ScreenSensitivity.SIGNIFICANT, luti_players
        )
    )
    print(
        f"Number of LUTI players who are very sensitive to Screen: {len(very_screen_sensitive_luti_players)}"
    )


def plot_screen_sensitivity_pie(ax: Axes, data: list[Response], colors: list[str]):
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

    ax.pie(
        values,
        labels=[*ScreenSensitivity],
        labeldistance=None,
        pctdistance=1.2,
        # Explode "No" (makes it look like the "Yes" responses are exploded together)
        explode=(0.03, 0, 0, 0),
        startangle=90,
        autopct="%1.1f%%",
        colors=colors,
    )

    return values


def plot_screen_sensitivity_breakdown(data: list[Response]):
    filtered_data = list(filter(has_reported("sensitive"), data))
    disabled_players = list(filter(lambda res: res["disabled"], filtered_data))
    neurodivergent_players = list(filter(lambda res: res["neurodiverse"], filtered_data))

    theme = [
        colors.SENSITIVITY["no"],
        colors.SENSITIVITY["little"],
        colors.SENSITIVITY["mild"],
        colors.SENSITIVITY["significant"],
    ]

    fig, ax = plt.subplots(1, 3, figsize=(12, 5))
    fig.suptitle(
        "Are you sensitive to the visual or audio effects of Splattercolor Screen?",
        fontsize="xx-large",
    )
    ax[0].set_title("All respondents", pad=20)
    all_players_breakdown = plot_screen_sensitivity_pie(ax[0], filtered_data, theme)
    ax[1].set_title("Neurodivergent players", pad=20)
    neurodivergent_breakdown = plot_screen_sensitivity_pie(ax[1], neurodivergent_players, theme)
    ax[2].set_title("Disabled players", pad=20)
    disabled_breakdown = plot_screen_sensitivity_pie(ax[2], disabled_players, theme)

    # Shared legend
    # https://pythonguides.com/matplotlib-multiple-pie-charts/
    fig.legend(
        ScreenSensitivity,
        loc="outside lower center",
        ncols=4,
        frameon=False,
    )

    fig.savefig("out/screen_sensitivity_breakdown.png")

    # Also generate HTML for embedding in the essay
    print("\nScreen sensitivity breakdown HTML\n\n")
    print(
        p.table(
            p.thead(
                p.tr(p.th(), *[p.th(scope="col")(s) for s in ScreenSensitivity]),
            ),
            p.tbody(
                p.tr(p.th(scope="row")("All respondents"), *[p.td(f"{s/len(filtered_data)*100:.1f}%") for s in all_players_breakdown]),
                p.tr(p.th(scope="row")("Neurodiverse players"), *[p.td(f"{s/len(neurodivergent_players)*100:.1f}%") for s in neurodivergent_breakdown]),
                p.tr(p.th(scope="row")("Disabled players"), *[p.td(f"{s/len(disabled_players)*100:.1f}%") for s in disabled_breakdown]),
            )
        )
    )


def plot_xrank_vs_screen_sensitivity(data: list[Response]):
    x_ranked_players = list(filter(has_reported("x_power"), data))
    matrix: list[list[float]] = [
        [
            res["x_power"]
            for res in x_ranked_players
            if res["sensitive"] == sensitivity and res["x_power"]
        ]
        for sensitivity in ScreenSensitivity
    ]

    tick_labels = ["Not sensitive", *list(ScreenSensitivity)[1:]]

    theme_face = [
        colors.SENSITIVITY_LIGHT["no"],
        colors.SENSITIVITY_LIGHT["little"],
        colors.SENSITIVITY_LIGHT["mild"],
        colors.SENSITIVITY_LIGHT["significant"],
    ]
    theme_line = [
        colors.SENSITIVITY_DARK["no"],
        colors.SENSITIVITY_DARK["little"],
        colors.SENSITIVITY_DARK["mild"],
        colors.SENSITIVITY_DARK["significant"],
    ]

    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_title(
        "X Rank Power by Splattercolor Screen Sensitivity", fontsize="xx-large"
    )
    boxplot = ax.boxplot(
        matrix,
        sym="",
        tick_labels=tick_labels,
        patch_artist=True,
    )

    # Apply theme
    for box, median, whisker, cap, face, line in zip(
        boxplot['boxes'],
        boxplot['medians'],
        batched(boxplot['whiskers'], 2),
        batched(boxplot['caps'], 2),
        theme_face,
        theme_line,
    ):
        box.set_facecolor(face)
        box.set_edgecolor(line)
        median.set_color(line)
        whisker[0].set_color(line)
        cap[0].set_color(line)
        whisker[1].set_color(line)
        cap[1].set_color(line)

    ax.grid(axis="y")
    ax.set_ylabel("Highest X Rank Power")
    ax.set_xlabel("Sensitivity to Splattercolor Screen", fontsize="large")
    fig.savefig("out/xrank_vs_screen_sensitivity.png")

    # And some HTML
    print("\nX Rank vs Screen sensitivity HTML\n\n")
    print(
        p.table(
            p.thead(
                p.tr(
                    p.th(),
                    *[p.th(scope="col")(label) for label in tick_labels],
                ),
            ),
            p.tbody(
                p.tr(
                    p.th(scope="row")("Sample size"),
                    *[p.td(f"{len(set)}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Lowest non-outlier"),
                    *[p.td(f"{lowest_non_outlier(set):.1f}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("25th percentile"),
                    *[p.td(f"{statistics.quantiles(set, n=4)[0]:.1f}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Median"),
                    *[p.td(f"{statistics.median(set):.1f}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("75th percential"),
                    *[p.td(f"{statistics.quantiles(set, n=4)[2]:.1f}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Highest non-outlier"),
                    *[p.td(f"{highest_non_outlier(set):.1f}") for set in matrix]
                ),
            )
        )
    )


def plot_luti_vs_screen_sensitivity(data: list[Response]):
    filtered_data = [d for d in data if normalise_luti_division(d) is not None]
    matrix = [
        [
            # Ugly type cast. We know that this is a valid int as we removed
            # blank responses.
            # We subtract from 10 to ensure that highest-level players are
            # placed at the top of the chart.
            10 - cast(int, normalise_luti_division(res))
            for res in filtered_data
            if res["sensitive"] == sensitivity
        ]
        for sensitivity in ScreenSensitivity
    ]

    tick_labels = ["Not sensitive", *list(ScreenSensitivity)[1:]]

    # Scale violin width according to sample size
    counts = [len(col) for col in matrix]
    widths = [0.8 * col / max(counts) for col in counts]

    theme_face = [
        colors.SENSITIVITY_LIGHT["no"],
        colors.SENSITIVITY_LIGHT["little"],
        colors.SENSITIVITY_LIGHT["mild"],
        colors.SENSITIVITY_LIGHT["significant"],
    ]
    theme_line = [
        colors.SENSITIVITY_DARK["no"],
        colors.SENSITIVITY_DARK["little"],
        colors.SENSITIVITY_DARK["mild"],
        colors.SENSITIVITY_DARK["significant"],
    ]

    def format_div(n: int):
        return str(10 - n) if n != 10 else "X"

    divisions_numeric = range(11)
    divisions_label = [format_div(n) for n in divisions_numeric]

    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_title(
        "LUTI Division by Splattercolor Screen Sensitivity", fontsize="xx-large"
    )
    ax.violinplot(matrix, facecolor=theme_face, linecolor=theme_line, widths=widths)
    ax.grid(axis="y")
    ax.set_ylabel("Luti division (higher is better)")
    ax.set_xlabel("Sensitivity to Splattercolor Screen", fontsize="large")

    ax.set_yticks(divisions_numeric)
    ax.set_yticklabels(divisions_label)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(tick_labels)

    fig.savefig("out/luti_vs_screen_sensitivity.png")

    # And some HTML
    print("\nLUTI Division vs Screen sensitivity HTML\n\n")
    print(
        p.table(
            p.thead(
                p.tr(
                    p.th(),
                    *[p.th(scope="col")(label) for label in tick_labels],
                ),
            ),
            p.tbody(
                p.tr(
                    p.th(scope="row")("Sample size"),
                    *[p.td(f"{len(set)}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Lowest division"),
                    *[p.td(f"{format_div(min(set))}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("25th percentile"),
                    *[p.td(f"{format_div(round(statistics.quantiles(set, n=4)[0]))}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Median"),
                    *[p.td(f"{format_div(round(statistics.median(set)))}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("75th percential"),
                    *[p.td(f"{format_div(round(statistics.quantiles(set, n=4)[2]))}") for set in matrix]
                ),
                p.tr(
                    p.th(scope="row")("Highest division"),
                    *[p.td(f"{format_div(max(set))}") for set in matrix]
                ),
            )
        )
    )


if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    data = load_data()
    completion_stats(data)
    diversity_stats(data)
    screen_ban_statistics(data)
    competitive_rank_statistics(data)
    plot_screen_sensitivity_breakdown(data)
    plot_xrank_vs_screen_sensitivity(data)
    plot_luti_vs_screen_sensitivity(data)
