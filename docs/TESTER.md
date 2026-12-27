# Testing Ex-Voco, Tour Jean-sans-Peur version

*State as of 2026-12-27. The guide for the first version (3D bust, live conversation on a GPU machine) is on the
[`main` branch](https://github.com/MajesticLog/ex-voco/blob/main/docs/TESTER.md).*

## Online

Open <https://potiron-ex-voco-tour.static.hf.space>, on a computer or a phone, with the sound on. Nothing to install.
Some antivirus software (Avast) blocks this domain: use another device in that case.

## On your computer

You need Python 3 and a recent Chrome, Edge or Firefox.

```sh
git clone -b tour-jean-sans-peur https://github.com/MajesticLog/ex-voco.git
cd ex-voco                      # start the server from the repository root, not from site/
python -m http.server 8000
```

Open <http://localhost:8000/site/>. If you see "Error code: 404", the server was started from the wrong folder.

## What to try

1. The home page is in French and shows five portraits. Four are marked "Bientôt" ("Coming soon") and do not open.
2. Open John the Fearless and click a question: the answer plays with sound and the face speaks, with a note saying
   it is animated by AURA. Clicking another question interrupts the first one.
3. **Mode d'emploi** ("How it works") opens a panel in three steps; Escape or a click closes it.
4. The language button switches to English (`?langue=en` starts in English).

There is no **Talk** button in this version, and the page should never ask for the microphone.

## Automated test

The test covers Chromium and Firefox, in desktop and phone sizes. Its criteria are listed at the top of the file.

```sh
uv run --with playwright==1.65.3 python outils/tests/tester_tour.py OUTPUT_FOLDER https://potiron-ex-voco-tour.static.hf.space
```

Last run online: 2026-12-27, no failure, no console error, no missing file.
Known problem: without an address, the script should test the local copy, but it stops on an error at line 29
(`NameError: name 'PAGE' is not defined`). To be fixed, see `TODO.md`.

## Still to check by hand

- The voice and the face of John the Fearless on a real phone (iPhone, Android): Playwright only simulates the size.
- The link preview in a messaging app.

## Licences

Non-commercial use only (AURA weights are CC BY-NC 4.0). Every image, model and voice is listed in
[`CREDITS.md`](../CREDITS.md).
