from bodega import licenses
from bodega.licenses import ERROR, INFO, WARN, Component


def levels(findings):
    return {(f.component, f.level) for f in findings}


def test_known_entries_are_all_unverified():
    # Guard: nobody flips 'verified' without reading the upstream text.
    assert all(not c.verified for c in licenses.KNOWN.values())


def test_dev_mode_warns_but_passes_for_unverified_open_components():
    f = licenses.check(licenses.resolve(["wine", "dxvk"]))
    assert licenses.passed(f)
    assert ("wine", WARN) in levels(f)


def test_release_mode_fails_on_unverified():
    f = licenses.check(licenses.resolve(["wine"]), release=True)
    assert not licenses.passed(f)


def test_release_passes_when_verified_and_allowed():
    c = Component("lib", "x", "MIT", "yes", verified=True, verified_on="2026-01-01", verified_by="me")
    assert licenses.passed(licenses.check([c], release=True))


def test_non_commercial_is_always_an_error():
    c = Component("lib", "x", "CC-BY-NC-4.0", "no", verified=True)
    assert ("lib", ERROR) in levels(licenses.check([c]))


def test_unclear_terms_error_only_in_release():
    d3d = licenses.KNOWN["d3dmetal"]
    assert licenses.passed(licenses.check([d3d]))
    assert not licenses.passed(licenses.check([d3d], release=True))


def test_lgpl_adds_obligation_note_and_rosetta_flags_availability():
    f = licenses.check(licenses.resolve(["wine", "rosetta2"]))
    assert ("wine", INFO) in levels(f)
    assert any(x.component == "rosetta2" and "availability" in x.message for x in f)


def test_every_known_component_names_an_owner():
    assert all(c.owner for c in licenses.KNOWN.values())


def test_new_components_are_registered():
    for name in ("dxmt", "hangover", "fex-darwin-fork", "vkd3d", "vkd3d-proton"):
        assert name in licenses.KNOWN


def test_vkd3d_and_vkd3d_proton_are_distinct_and_only_the_latter_is_unclear():
    assert licenses.KNOWN["vkd3d"].commercial_use == "yes"
    assert licenses.KNOWN["vkd3d-proton"].commercial_use == "unclear"
    assert licenses.KNOWN["vkd3d-proton"].license == "unverified"


def test_vkd3d_proton_blocks_a_release_but_only_warns_in_dev():
    comps = licenses.resolve(["vkd3d-proton"])
    assert licenses.passed(licenses.check(comps))
    assert not licenses.passed(licenses.check(comps, release=True))


def test_dxmt_licence_is_on_the_weak_copyleft_list_and_gets_the_obligation_note():
    f = licenses.check(licenses.resolve(["dxmt"]))
    assert ("dxmt", INFO) in levels(f)


def test_fork_and_upstream_fex_carry_availability_risk():
    f = licenses.check(licenses.resolve(["fex-emu", "fex-darwin-fork", "hangover"]))
    risky = {x.component for x in f if "availability" in x.message}
    assert risky == {"fex-emu", "fex-darwin-fork", "hangover"}


def test_unknown_component_raises():
    import pytest
    with pytest.raises(KeyError):
        licenses.resolve(["nope"])
