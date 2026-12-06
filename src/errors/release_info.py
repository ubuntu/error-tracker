"""Release metadata shared by the API and the /status/ checks.

The release list comes from distro-info-data, so interim releases drop out
about nine months after they are released and LTSes stay until their
standard support ends.
"""

import datetime
import re

import distro_info

# The suffix used by the counting-normalised series: the same release with
# RecoverableProblem reports subtracted, which reproduces 12.04-era counting.
STANDARDS_SUFFIX = " (excluding recoverable problems)"

# If you add or change colors here, also update the colors in
# errors/static/js/most_common_problems.js.
#
# Releases that are supported at the same time must have distinct colours
# with at least 3:1 contrast on white (tests/test_release_info.py). Colours
# of releases that are never supported together may repeat. The entries
# before 22.04 keep the old ROYGBV cycle; they only appear on the bucket page.
release_color_mapping = {
    "Ubuntu 12.04": "#29b458",  # green
    "Ubuntu 12.10": "#05b8ea",  # blue
    "Ubuntu 13.04": "#4f2f8e",  # violet
    "Ubuntu 13.10": "#d20700",  # red
    "Ubuntu 14.04": "#ff8b00",  # orange
    "Ubuntu 14.10": "#d9c200",  # yellow
    "Ubuntu 15.04": "#00e600",  # green
    "Ubuntu 15.10": "#05ead3",  # blue
    "Ubuntu 16.04": "#7e2f8e",  # violet
    "Ubuntu 16.10": "#ff0900",  # red
    "Ubuntu 17.04": "#ffae00",  # orange
    "Ubuntu 17.10": "#ffe81a",  # yellow
    "Ubuntu 18.04": "#228b22",  # green
    "Ubuntu 18.10": "#0066ff",  # blue
    "Ubuntu 19.04": "#b353c6",  # violet
    "Ubuntu 19.10": "#d20700",  # red
    "Ubuntu 20.04": "#dd4814",  # orange
    "Ubuntu 20.10": "#d9c200",  # yellow
    "Ubuntu 21.04": "#00e600",  # green
    "Ubuntu 21.10": "#05ead3",  # blue
    "Ubuntu 22.04": "#0072B2",  # blue
    "Ubuntu 22.10": "#ff0900",  # red
    "Ubuntu 23.04": "#ffae00",  # orange
    "Ubuntu 23.10": "#ffe81a",  # yellow
    "Ubuntu 24.04": "#D55E00",  # vermillion
    "Ubuntu 24.10": "#05b8ea",  # blue
    "Ubuntu 25.04": "#7e2f8e",  # violet
    "Ubuntu 25.10": "#ff0900",  # red
    "Ubuntu 26.04": "#009E73",  # green
    "Ubuntu 26.10": "#B07AA1",  # purple
    "Ubuntu 27.04": "#E7298A",  # magenta
}

precise_standards_color_mapping = {
    "Ubuntu 12.10": "#8edbf4",
    "Ubuntu 13.04": "#9f8acb",
    "Ubuntu 13.10": "#d26c69",
    "Ubuntu 14.04": "#ffc580",
    "Ubuntu 14.10": "#ece180",
    "Ubuntu 15.04": "#73e673",
    "Ubuntu 15.10": "#00faed",
    "Ubuntu 16.04": "#9859a5",
    "Ubuntu 16.10": "#ff524d",
    "Ubuntu 17.04": "#fabd39",
    "Ubuntu 17.10": "#f5efbc",
    "Ubuntu 18.04": "#32cd32",
    "Ubuntu 18.10": "#99c2ff",
    "Ubuntu 19.04": "#b88bc1",
    "Ubuntu 19.10": "#d26c69",
    "Ubuntu 20.04": "#f29573",
    "Ubuntu 20.10": "#ece180",
    "Ubuntu 21.04": "#73e673",
    "Ubuntu 21.10": "#00faed",
    "Ubuntu 22.04": "#9859a5",
    "Ubuntu 22.10": "#ff524d",
    "Ubuntu 23.04": "#fabd39",
    "Ubuntu 23.10": "#f5efbc",
    "Ubuntu 24.04": "#73e673",
    "Ubuntu 24.10": "#8edbf4",
    "Ubuntu 25.04": "#00faed",
    "Ubuntu 25.10": "#9859a5",
    "Ubuntu 26.04": "#fabd39",
    "Ubuntu 26.10": "#f5efbc",
    "Ubuntu 27.04": "#00faed",
}


# Colours for a release that distro-info-data already lists but that has no
# entry in release_color_mapping yet (for example a new development release
# after a distro-info-data SRU). They are disjoint from the colours of the
# currently supported releases, at least 3:1 on white, and indexed by the
# release's position in the six-monthly cadence, so up to four consecutive
# unmapped releases still get distinct colours instead of all being black.
FALLBACK_COLORS = ("#332288", "#882255", "#117733", "#996600")

_VERSION_RE = re.compile(r"^Ubuntu (\d{2})\.(\d{2})$")


def release_color(release):
    """Return the graph colour for ``release`` ("Ubuntu YY.MM")."""
    color = release_color_mapping.get(release)
    if color:
        return color
    match = _VERSION_RE.match(release)
    if not match:
        return "#000000"
    year, month = (int(part) for part in match.groups())
    return FALLBACK_COLORS[(year * 2 + (month > 6)) % len(FALLBACK_COLORS)]


def standards_key(release):
    """Return the API key of the counting-normalised series of ``release``."""
    return release + STANDARDS_SUFFIX


def _api_name(version):
    return "Ubuntu %s" % version.replace(" LTS", "")


def _version_tuple(release):
    return tuple(int(part) for part in release.split(" ")[1].split("."))


def supported_releases(today=None, info=None):
    """Return the releases with standard support, oldest first.

    ``info`` is injectable for tests; by default the installed
    distro-info-data is used.
    """
    if today is None:
        today = datetime.date.today()
    if info is None:
        info = distro_info.UbuntuDistroInfo()
    return [_api_name(version) for version in info.supported(today, result="release")]


def dropdown_releases(today=None, info=None):
    """Return the releases offered by the front-page release filter.

    This is every release that still receives error reports, standard or
    ESM support, newest first: the same set the most-common-problems table
    aggregates for "all" (cassie.get_bucket_counts), so each release in that
    table can also be selected on its own.
    """
    if today is None:
        today = datetime.date.today()
    if info is None:
        info = distro_info.UbuntuDistroInfo()
    versions = set(info.supported(today, result="release"))
    versions.update(info.supported_esm(today, result="release"))
    return sorted((_api_name(v) for v in versions), key=_version_tuple, reverse=True)


def average_crashes_keys(today=None, info=None):
    """Return the expected average-crashes series keys, in API order."""
    keys = []
    for release in supported_releases(today=today, info=info):
        keys.append(standards_key(release))
        keys.append(release)
    return keys


def average_crashes_ok(objects, today=None, info=None):
    """Return True if the API series objects match the expected keys."""
    return average_crashes_keys(today=today, info=info) == [obj["key"] for obj in objects]
