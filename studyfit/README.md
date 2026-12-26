# studyfit

Fits your study tasks into the free hours you have before each deadline.
Needs Python 3.9 or newer and nothing else.

```
pip install .
studyfit free weekdays 2h
studyfit add "Database lab" --due 2027-01-08 --needs 5h
studyfit plan
```

If `pip` is not found, create and activate a virtual environment first:

```
python3 -m venv ~/.venvs/studyfit
source ~/.venvs/studyfit/bin/activate
```

## Commands

| Command | What it does |
| --- | --- |
| `studyfit free DAYS TIME` | Set free time. DAYS is `weekdays`, `weekends`, `daily` or a list such as `mon,wed`. `0h` clears a day. |
| `studyfit add NAME --due DATE --needs TIME` | Add a task. |
| `studyfit plan` | Show what to study on which day. Exits with 1 if something does not fit. |
| `studyfit done NAME --spent TIME` | Log time spent, so the next plan only covers what is left. |
| `studyfit done NAME` | Finish a task. |
| `studyfit list` | Show tasks and the time left on each. |

Times look like `2h`, `90m` or `1h30m`.

## How it plans

The earliest deadline gets your free time first, starting today. Work finishes
before the due date, so the due date itself is never used.

Data is kept in `~/.studyfit.json`. Set `STUDYFIT_FILE` to use another file.

## Tests

```
python3 -m unittest tests.test_studyfit
```
