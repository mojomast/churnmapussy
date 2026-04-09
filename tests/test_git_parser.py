from churnmap.git_parser import parse_git_log


def test_parse_git_log(git_repo):
    commits = parse_git_log(str(git_repo))
    assert len(commits) == 2
    assert sorted(commits[-1].files) == ["docs/note.md", "src/a.py", "src/b.py"]
