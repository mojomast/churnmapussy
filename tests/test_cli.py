from churnmap.cli import main


def test_cli_invocation(git_repo, capsys):
    exit_code = main(
        [str(git_repo), "--format", "ascii", "--show-alliances", "--show-borders"]
    )
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "ChurnMap" in captured.out
