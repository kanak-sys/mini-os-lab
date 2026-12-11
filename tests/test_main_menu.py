import main_menu


def feed(monkeypatch, answers):
    """Make input() return the given answers one by one."""
    it = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(it))


def test_read_numbers_uses_default(monkeypatch):
    feed(monkeypatch, [""])
    assert main_menu.read_numbers("x", [1, 2]) == [1, 2]


def test_read_numbers_retries_after_bad_input(monkeypatch):
    feed(monkeypatch, ["abc", "1 2 3"])
    assert main_menu.read_numbers("x", [9]) == [1, 2, 3]


def test_read_numbers_rejects_below_minimum(monkeypatch):
    feed(monkeypatch, ["0", "5"])
    assert main_menu.read_numbers("x", [9], minimum=1) == [5]


def test_read_number_enforces_range(monkeypatch):
    feed(monkeypatch, ["99", "2"])
    assert main_menu.read_number("x", 1, minimum=1, maximum=4) == 2


def test_scheduling_defaults_run_fcfs(monkeypatch, capsys):
    feed(monkeypatch, ["", "", "", ""])
    main_menu.run_scheduling()
    out = capsys.readouterr().out
    assert "FCFS" in out
    assert "Average waiting time: 3.33" in out


def test_scheduling_round_robin(monkeypatch, capsys):
    feed(monkeypatch, ["", "", "", "4", "2"])
    main_menu.run_scheduling()
    out = capsys.readouterr().out
    assert "Round Robin (quantum=2)" in out
    assert "P1(0-2)" in out


def test_scheduling_length_mismatch(monkeypatch, capsys):
    feed(monkeypatch, ["0 1", "", ""])
    main_menu.run_scheduling()
    assert "same number of values" in capsys.readouterr().out


def test_memory_defaults(monkeypatch, capsys):
    feed(monkeypatch, ["", ""])
    main_menu.run_memory()
    out = capsys.readouterr().out
    assert "Best Fit" in out
    assert "(internal fragmentation): 433" in out


def test_paging_defaults(monkeypatch, capsys):
    feed(monkeypatch, ["", ""])
    main_menu.run_paging()
    out = capsys.readouterr().out
    assert "Page faults: 10" in out
    assert "Page faults: 9" in out
    assert "Page faults: 7" in out


def test_banker_default_request_granted(monkeypatch, capsys):
    feed(monkeypatch, ["", ""])
    main_menu.run_banker()
    assert "granted: system stays safe" in capsys.readouterr().out


def test_banker_unsafe_request_denied(monkeypatch, capsys):
    feed(monkeypatch, ["4", "3 3 0"])
    main_menu.run_banker()
    assert "unsafe" in capsys.readouterr().out


def test_menu_exits_on_zero(monkeypatch, capsys):
    feed(monkeypatch, ["0"])
    main_menu.main()
    assert "Goodbye!" in capsys.readouterr().out


def test_menu_rejects_invalid_choice(monkeypatch, capsys):
    feed(monkeypatch, ["9", "0"])
    main_menu.main()
    assert "from 0 to 6" in capsys.readouterr().out