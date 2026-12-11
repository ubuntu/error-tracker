"""Release metadata shared by the API and the /status/ checks.

The release list comes from distro-info-data, so interim releases drop out
about nine months after they are released and LTSes stay until their
standard support ends.
"""

import datetime
import re

import distro_info

# Graph colours, indexed by the release's position in the six-monthly
# cadence: consecutive releases get consecutive indices, so any twelve
# consecutive releases cover the palette exactly once. The front page
# plots the standard-supported set, whose span from the oldest to the
# newest release is at most twelve six-monthly releases (an LTS is
# supported from about six months before its release until five years and
# a few weeks after it, and interims live nine months), so the plotted
# releases always get distinct colours. Releases six years apart share a
# colour; they are never plotted together on the front page. Every colour
# has at least 3:1 contrast on white (tests/test_release_info.py).
PALETTE = (
    "#0072B2",  # blue
    "#332288",  # navy
    "#117733",  # dark green
    "#CC79A7",  # pink
    "#D55E00",  # vermillion
    "#009E73",  # green
    "#AA4499",  # purple
    "#A6761D",  # brown
    "#E7298A",  # magenta
    "#882255",  # wine
    "#666666",  # grey
    "#E41A1C",  # red
)

_VERSION_RE = re.compile(r"^Ubuntu (\d{2})\.(\d{2})$")


def release_color(release):
    """Return the graph colour for ``release`` ("Ubuntu YY.MM")."""
    match = _VERSION_RE.match(release)
    if not match:
        return "#000000"
    year, month = (int(part) for part in match.groups())
    return PALETTE[(year * 2 + (month > 6)) % len(PALETTE)]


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


# The tracker has no reports before 12.04; keep older releases out of the
# instance graphs.
FIRST_RELEASE = (12, 4)


def all_releases(info=None):
    """Return every release the tracker has data for, oldest first.

    The instance graphs show historical releases too, so they need more
    than the supported set; the palette no longer doubles as their list.
    """
    if info is None:
        info = distro_info.UbuntuDistroInfo()
    releases = [_api_name(version) for version in info.get_all(result="release")]
    return [release for release in releases if _version_tuple(release) >= FIRST_RELEASE]


def average_crashes_keys(today=None, info=None):
    """Return the release keys the average-crashes API emits, in order."""
    return supported_releases(today=today, info=info)


def average_crashes_ok(objects, today=None, info=None):
    """Return True if the API series objects match the expected keys."""
    return average_crashes_keys(today=today, info=info) == [obj["key"] for obj in objects]
