import distro_info

from errors import release_info


class FakeDistroInfo:
    """Stand-in for distro_info.UbuntuDistroInfo with a fixed release set.

    These are synthetic versions that will not become outdated in the
    future: the stub ignores ``today``, so the tests do not depend on the
    real release set or the current date.
    """

    def supported(self, today, result):
        assert result == "release"
        return ["22.04 LTS", "24.04 LTS", "26.04 LTS", "26.10", "27.04"]

    def supported_esm(self, today, result):
        assert result == "release"
        return ["18.04 LTS", "20.04 LTS", "22.04 LTS", "24.04 LTS", "26.04 LTS"]

    def get_all(self, result):
        assert result == "release"
        return [
            "18.04 LTS",
            "20.04 LTS",
            "22.04 LTS",
            "22.10",
            "24.04 LTS",
            "24.10",
            "26.04 LTS",
            "26.10",
            "27.04",
        ]


def supported():
    return release_info.supported_releases(info=FakeDistroInfo())


def relative_luminance(color):
    def channel(value):
        value = value / 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(color, background="#FFFFFF"):
    lighter, darker = sorted(
        (relative_luminance(color), relative_luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def test_supported_releases_strips_lts_suffix():
    assert supported() == [
        "Ubuntu 22.04",
        "Ubuntu 24.04",
        "Ubuntu 26.04",
        "Ubuntu 26.10",
        "Ubuntu 27.04",
    ]


def test_average_crashes_keys_match_api_order():
    assert release_info.average_crashes_keys(info=FakeDistroInfo()) == supported()


def test_average_crashes_ok_accepts_expected_keys():
    keys = release_info.average_crashes_keys(info=FakeDistroInfo())
    assert release_info.average_crashes_ok(
        [{"key": key} for key in keys], info=FakeDistroInfo()
    )


def test_average_crashes_ok_rejects_a_missing_release():
    keys = release_info.average_crashes_keys(info=FakeDistroInfo())[:-1]
    assert not release_info.average_crashes_ok(
        [{"key": key} for key in keys], info=FakeDistroInfo()
    )


def test_supported_release_colours_are_distinct():
    colours = [release_info.release_color(r) for r in supported()]
    assert len(colours) == len(set(colours))


def test_palette_colours_have_contrast_on_white():
    for color in release_info.PALETTE:
        assert contrast(color) >= 3.0


def test_palette_is_injective_over_a_support_window():
    # A standard-supported set spans at most twelve six-monthly releases.
    window_size = 12
    assert len(release_info.PALETTE) >= window_size
    releases = [
        "Ubuntu %d.%02d" % (year, month) for year in range(20, 32) for month in (4, 10)
    ]
    for start in range(len(releases) - window_size + 1):
        window = releases[start : start + window_size]
        colours = [release_info.release_color(r) for r in window]
        assert len(colours) == len(set(colours))


def test_palette_covers_the_longest_support_window():
    # A supported set spans at most twelve six-monthly releases, so it gets
    # distinct colours iff no support window spans more releases than the
    # palette holds. supported() keeps a release until the later of its eol
    # and eol_server dates, starting from its created date; mirror that
    # here. getattr() keeps the test working with distro_info versions that
    # predate the eol-server column.
    info = distro_info.UbuntuDistroInfo()
    releases = info.get_all(result="object")
    for release in releases:
        eols = [
            date
            for date in (release.eol, getattr(release, "eol_server", None))
            if date is not None
        ]
        if not eols:
            continue
        end = max(eols)
        window = [r for r in releases if release.created <= r.created <= end]
        assert len(window) <= len(release_info.PALETTE)


def test_dropdown_releases_include_esm_newest_first():
    assert release_info.dropdown_releases(info=FakeDistroInfo()) == [
        "Ubuntu 27.04",
        "Ubuntu 26.10",
        "Ubuntu 26.04",
        "Ubuntu 24.04",
        "Ubuntu 22.04",
        "Ubuntu 20.04",
        "Ubuntu 18.04",
    ]


def test_all_releases_are_oldest_first_without_lts_suffix():
    assert release_info.all_releases(info=FakeDistroInfo()) == [
        "Ubuntu 18.04",
        "Ubuntu 20.04",
        "Ubuntu 22.04",
        "Ubuntu 22.10",
        "Ubuntu 24.04",
        "Ubuntu 24.10",
        "Ubuntu 26.04",
        "Ubuntu 26.10",
        "Ubuntu 27.04",
    ]


def test_unparseable_release_falls_back_to_black():
    assert release_info.release_color("Ubuntu RTM 14.09") == "#000000"
