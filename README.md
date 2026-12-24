# Splattercolor Screen Analysis

This repo contains the code I used to analyse the impact of Splattercolor Screen
in the competitive Splatoon community.

To preserve the privacy of respondents, the data used for analysis has been kept
private.

## Datasets

The 2026 Splatoon Community Census is run by [IsMiseRadha](https://bsky.app/profile/ismiseradha.bsky.social).
Contact them on Bluesky `@ismiseradha.bsky.social` for the data if you wish to 
do your own analysis, or run this code over the dataset yourself.

My own Splattercolor Survey was conducted by me as a part of my research for an
essay on Splattercolor Screen's impact on the competitive community. If you want
to use this data for your own research, please contact me on Discord `@hdsq`,
Bluesky `@maddyguthridge.com`, or Mastodon `@maddy@tech.lgbt`.

## Documentation and analysis

* For my Splattercolor Survey, you can information about the survey design, a
  list of questions, and discussion of questionaire design issues [here](./docs/Maddys_Splattercolor_Survey.md).
* Discussion of my analysis on the Splatoon Community Census shall be added 
  soon. I am currently busy due to the Christmas holidays, but will write it up
  when I next get a spare moment.

## Running

Use the [`uv`](https://docs.astral.sh/uv/) Python package manager to configure
dependencies.

| Dataset                        | Required input files   | Command                           |
| ------------------------------ | ---------------------- | --------------------------------- |
| 2026 Splatoon Community Census | `in/census_data.csv`   | `uv run analysis/census.py`        |
| Maddy's Splattercolor Survey   | `in/splattercolor.csv` | `uv run analysis/splattercolor.py` |

## Licensing

Various licenses have been applied throughout this work.

* The code for analysis uses the [GNU GPLv3 license](https://www.gnu.org/licenses/gpl-3.0.en.html).
* My survey, including documentation on its design within this repo is licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International</a>.
