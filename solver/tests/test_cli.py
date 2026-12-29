"""The solve command."""

import pytest

from turn_by_turn import cli


@pytest.fixture(autouse=True)
def use_shared_table(distances: bytearray, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "load_distance_table", lambda: distances)


def test_prints_the_shortest_solution(capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["R U"])
    out = capsys.readouterr().out
    assert "solution: U' R'\n" in out
    assert "moves: 2 " in out


def test_rotated_cube_is_already_solved(capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["U D'"])
    assert "(already solved)" in capsys.readouterr().out


def test_bad_notation_is_a_clean_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        cli.main(["R Q"])
    assert stopped.value.code == 2
    assert "'Q'" in capsys.readouterr().err


def test_never_prints_an_unchecked_solution(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "solve", lambda start, distances: ["U"])
    with pytest.raises(RuntimeError, match="solver bug"):
        cli.main(["R"])
