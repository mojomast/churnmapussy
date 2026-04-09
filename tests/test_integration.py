from churnmap.cli import main


def test_integration_on_churnmap_repo(churnmap_repo, capsys):
    assert main([str(churnmap_repo), "--format", "ascii"]) == 0
    out = capsys.readouterr().out
    assert "ChurnMap" in out
