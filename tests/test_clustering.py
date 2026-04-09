from churnmap.clustering import detect_communities


def test_detect_communities():
    matrix = {("a", "b"): 2, ("c", "d"): 1}
    alliances = detect_communities(matrix)
    assert alliances
    assert any(set(alliance.territories) == {"a", "b"} for alliance in alliances)
