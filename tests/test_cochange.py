from churnmap.cochange import build_cochange_matrix, build_territory_map
from churnmap.git_parser import parse_git_log


def test_build_cochange_matrix(git_repo):
    commits = parse_git_log(str(git_repo))
    matrix = build_cochange_matrix(commits, depth=1)
    assert matrix[("docs", "src")] == 1


def test_build_territory_map(git_repo):
    commits = parse_git_log(str(git_repo))
    territory_map = build_territory_map(commits, str(git_repo), depth=1)
    assert territory_map.total_commits == 2
    assert any(t.name == "src" for t in territory_map.territories)
