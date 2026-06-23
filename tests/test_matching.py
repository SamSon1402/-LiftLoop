from liftloop.matching import StoreFeatures, select_controls


def test_matches_nearest_within_banner_and_country():
    exposed = [StoreFeatures("e1", "FR", "Intermarché", 100)]
    pool = [
        StoreFeatures("c_far", "FR", "Intermarché", 180),
        StoreFeatures("c_near", "FR", "Intermarché", 104),
        StoreFeatures("c_wrong_banner", "FR", "Bricomarché", 100),
        StoreFeatures("c_wrong_country", "BE", "Intermarché", 100),
    ]
    assert select_controls(exposed, pool)["e1"] == ["c_near"]


def test_control_is_not_reused():
    exposed = [
        StoreFeatures("e1", "FR", "Intermarché", 100),
        StoreFeatures("e2", "FR", "Intermarché", 101),
    ]
    pool = [StoreFeatures("c1", "FR", "Intermarché", 100)]
    m = select_controls(exposed, pool)
    assert m["e1"] == ["c1"]
    assert m["e2"] == []
