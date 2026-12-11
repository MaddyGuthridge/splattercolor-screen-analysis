"""
Splattercolor Screen Data Analysis
==================================
"""

import csv
from collections.abc import Callable
from typing import TypedDict

FILENAME = "Splatoon_Community_Census_2026_Responses_selected_questions_for_screen_analysis.csv"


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


def main():
    data = load_data()
    print(f"Number of responses: {len(data)}")
    screen_sensitive_players = list(filter(is_screen_sensitive, data))
    print(f"Number of screen-sensitive players: {len(screen_sensitive_players)}")
    very_screen_sensitive_players = list(filter(is_very_screen_sensitive, data))
    print(f"Number of very screen-sensitive players: {len(very_screen_sensitive_players)}")

    disabled_players = list(filter(is_disabled, data))
    print(f"Number of disabled players: {len(disabled_players)}")

    neurodivergent_players = list(filter(is_neurodivergent, data))
    print(f"Number of neurodivergent players: {len(neurodivergent_players)}")

    disabled_screen_sensitive_players = list(
        filter(is_disabled, screen_sensitive_players)
    )
    print(
        f"Number of screen-sensitive disabled players: {len(disabled_screen_sensitive_players)}"
    )
    neurodivergent_screen_sensitive_players = list(
        filter(is_neurodivergent, screen_sensitive_players)
    )
    print(
        f"Number of screen-sensitive neurodivergent players: {len(neurodivergent_screen_sensitive_players)}"
    )

    screen_banners = list(filter(would_ban_screen, data))
    screen_accepters = list(filter(negate(would_ban_screen), data))
    print(f"Number of players who would ban screen: {len(screen_banners)}")

    # Disability and screen bans
    # ==========================
    disabled_screen_banners = list(filter(is_disabled, screen_banners))
    print(
        f"Number of disabled players who would ban screen: {len(disabled_screen_banners)}"
    )
    neurodivergent_screen_banners = list(filter(is_neurodivergent, screen_banners))
    print(
        f"Number of neurodivergent players who would ban screen: {len(neurodivergent_screen_banners)}"
    )
    disabled_or_neurodivergent_screen_banners = list(
        filter(any_of(is_disabled, is_neurodivergent), screen_banners)
    )
    print(
        f"Number of disabled or neurodivergent players who would ban screen: {len(disabled_or_neurodivergent_screen_banners)}"
    )

    # Screen sensitivity and screen bans
    screen_sensitive_screen_banners = list(filter(is_screen_sensitive, screen_banners))
    print(
        f"Number of screen-sensitive players who would ban screen: {len(screen_sensitive_screen_banners)}"
    )
    screen_sensitive_screen_accepters = list(
        filter(is_screen_sensitive, screen_accepters)
    )
    print(
        f"Number of screen-sensitive players who would not ban screen: {len(screen_sensitive_screen_accepters)}"
    )
    very_screen_sensitive_screen_banners = list(filter(is_very_screen_sensitive, screen_banners))
    print(
        f"Number of very screen-sensitive players who would ban screen: {len(very_screen_sensitive_screen_banners)}"
    )


if __name__ == "__main__":
    main()
