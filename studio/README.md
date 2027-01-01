# Inside the studio

The window looks west toward Manhattan. The sky follows New York daylight. Snow or rain appears with the weather, and the cat ignores all of it.

- The left screen cycles through the latest public commit from three recently updated repositories. These are repository changes, including collaborator or merge commits. The profile repository itself is excluded.
- Each book represents a primary language in my public projects. The shelf fits six. Book labels include TS for TypeScript, JS for JavaScript, PY for Python, and SW for Swift.
- The second screen illustrates signals passing through a neural network. The plane, moon and stars are decorative.
- The bottom strip counts public repositories and followers. Active days and the longest run use GitHub’s public contribution calendar over the most recent 365 available dates.

A scheduled GitHub Action rebuilds two self-contained SVGs every three hours and when the generator or workflow changes on main. Updates can be delayed by Actions or image caching. No code runs on your device beyond SVG animation. Reduced-motion settings stop the motion in supported viewers.

Weather comes from [Open-Meteo](https://open-meteo.com/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The illustration groups weather codes and rounds the temperature to whole degrees Fahrenheit. The location is central New York City. No visitor location is used.

## Rebuild locally

Use Python 3.11 or newer from the repository root. Run `python studio/build.py --sample` for the offline example or `python studio/build.py` to fetch public data. Run `python -m unittest discover -s studio` to test the generator without network access.

If weather is unavailable, the window uses local time and omits weather readings. If the calendar is incomplete, the strip shows only verified public profile totals. Failure to load the profile or three public repository commits stops the refresh, leaving the previous files intact. No API key is required.
