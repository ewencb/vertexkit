from vertexkit.frontends.cli import main


class TestCli:
    def test_cli_runs_a_fight(self, capsys):
        main(["--seed", "1"])
        assert "wins!" in capsys.readouterr().out
