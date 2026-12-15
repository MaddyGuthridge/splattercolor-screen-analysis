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

## Running

Use the [`uv`](https://docs.astral.sh/uv/) Python package manager to configure
dependencies.

| Dataset                        | Required input files   | Command                           |
| ------------------------------ | ---------------------- | --------------------------------- |
| 2026 Splatoon Community Census | `in/census_data.csv`   | `uv run analysis/census.py`        |
| Maddy's Splattercolor Survey   | `in/splattercolor.csv` | `uv run analysis/splattercolor.py` |
