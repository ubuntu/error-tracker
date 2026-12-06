from errors import release_info


class FakeDistroInfo:
    """Stand-in for distro_info.UbuntuDistroInfo with a fixed release set."""

    def supported(self, today, result):
        assert result == "release"
        return ["22.04 LTS", "24.04 LTS", "26.04 LTS", "26.10", "27.04"]

    def supported_esm(self, today, result):
        assert result == "release"
        return ["18.04 LTS", "20.04 LTS", "22.04 LTS", "24.04 LTS", "26.04 LTS"]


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
    assert release_info.average_crashes_keys(info=FakeDistroInfo()) == [
        "Ubuntu 22.04 (excluding recoverable problems)",
        "Ubuntu 22.04",
        "Ubuntu 24.04 (excluding recoverable problems)",
        "Ubuntu 24.04",
        "Ubuntu 26.04 (excluding recoverable problems)",
        "Ubuntu 26.04",
        "Ubuntu 26.10 (excluding recoverable problems)",
        "Ubuntu 26.10",
        "Ubuntu 27.04 (excluding recoverable problems)",
        "Ubuntu 27.04",
    ]


def test_average_crashes_ok_accepts_expected_keys():
    keys = release_info.average_crashes_keys(info=FakeDistroInfo())
    assert release_info.average_crashes_ok(
        [{"key": key} for key in keys], info=FakeDistroInfo()
    )


def test_average_crashes_ok_rejects_a_missing_release():
    keys = release_info.average_crashes_keys(info=FakeDistroInfo())[:-2]
    assert not release_info.average_crashes_ok(
        [{"key": key} for key in keys], info=FakeDistroInfo()
    )


def test_every_supported_release_has_a_colour():
    for release in supported():
        assert release in release_info.release_color_mapping


def test_supported_release_colours_are_distinct():
    colours = [release_info.release_color_mapping[r] for r in supported()]
    assert len(colours) == len(set(colours))


def test_supported_release_colours_have_contrast_on_white():
    for release in supported():
        assert contrast(release_info.release_color_mapping[release]) >= 3.0


def test_standards_key_matches_average_crashes_keys():
    keys = release_info.average_crashes_keys(info=FakeDistroInfo())
    assert keys[0::2] == [release_info.standards_key(r) for r in supported()]
    assert keys[1::2] == supported()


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


def test_release_color_uses_mapping():
    for release, color in release_info.release_color_mapping.items():
        assert release_info.release_color(release) == color


def test_unmapped_consecutive_releases_get_distinct_fallbacks():
    unmapped = ["Ubuntu 27.10", "Ubuntu 28.04", "Ubuntu 28.10", "Ubuntu 29.04"]
    for release in unmapped:
        assert release not in release_info.release_color_mapping
    colours = [release_info.release_color(r) for r in unmapped]
    assert len(set(colours)) == len(unmapped)
    supported_colours = {release_info.release_color_mapping[r] for r in supported()}
    assert not supported_colours & set(colours)


def test_fallback_colours_have_contrast_on_white():
    for color in release_info.FALLBACK_COLORS:
        assert contrast(color) >= 3.0


def test_unparseable_release_falls_back_to_black():
    assert release_info.release_color("Ubuntu RTM 14.09") == "#000000"
