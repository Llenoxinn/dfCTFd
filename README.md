# dfCTFd

dfCTFd runs capture-the-flag (CTF) competitions for students at the University of
the Philippines Cebu. In a CTF, teams solve security puzzles. Each solved puzzle
reveals a hidden text called a flag, which they submit for points.

[CTFd](https://github.com/CTFd/CTFd) provides the accounts, teams, challenges and
scoreboard. This repository adds what an organizer would otherwise work out alone:
HTTPS, a safe first setup, rules for who may join, backups, dfCTF styling, sample
challenges, and guides for people who have never hosted an event.

This is a student project, not an official University or CTFd project.

![dfCTF home page with buttons to the challenges and the rules](docs/images/home.png)

**Contents:** [What players see](#what-players-see) ·
[Two ways to host](#two-ways-to-host) ·
[Try it on your computer](#try-it-on-your-computer) ·
[Running an event](#running-an-event) ·
[Challenges](#challenges) ·
[How it works](#how-it-works) ·
[Tests](#tests) ·
[Status](#status)

## What players see

The screenshots show made-up teams and placeholder challenges.

**The challenge board.** Solved challenges get a green border.

![Challenge board grouped by category, with solved challenges outlined in green](docs/images/challenges.png)

**A challenge.** Players read the description, download any files, and submit the flag.

![Night Shift challenge with its description, a hint, a file to download and a box for the flag](docs/images/challenge.png)

**The scoreboard,** here in light mode. Players can switch between light and dark.

![Scoreboard with a chart of team scores over time and a ranked list of seven teams](docs/images/scoreboard.png)

## Two ways to host

`MODE` in the settings file picks one. Both need an account to see challenges,
players or scores.

| | Online | Face-to-face |
| --- | --- | --- |
| `MODE` | `online` | `local` |
| Runs on | Rented servers | Computers at the venue |
| Players open | A public domain | An address on the event network |
| Accounts | Players register with a UP email and a code, then confirm the email | Organizers create them from a list |
| Without a UP email | An organizer creates the account | Same as everyone else |
| Needs internet | Yes | Only for the first download |
| Guide | [Online setup](docs/guides/online-setup.md) | [Face-to-face setup](docs/guides/face-to-face-setup.md) |

An `up.edu.ph` address does not always show which campus someone is from, so give the
registration code only to UP Cebu groups.

## Try it on your computer

You need [Docker](https://docs.docker.com/get-started/get-docker/) and Python 3.10 or
newer. There are no Python packages to install.

```bash
git clone https://github.com/Llenoxinn/dfCTFd.git
cd dfCTFd
python scripts/dfctfd.py init
python scripts/dfctfd.py up
```

On Ubuntu, type `python3` instead of `python`.

`init` creates `.env`, the settings file, with random passwords in it. `up` downloads
the images, completes CTFd's setup and starts the site. It ends with:

```text
Setup finished. Sign in as organizer.
The site is running.
```

Open <https://localhost> and sign in as `organizer`, using the `ADMIN_PASSWORD` from
`.env`. The browser warns about the certificate because your own computer made it.
No other device can open the site until you change `BIND_ADDRESS`.

To stop the site and keep its data, run `docker compose stop`. If something fails, look
up the message in [Troubleshooting](docs/guides/troubleshooting.md).

## Running an event

Run each command as `python scripts/dfctfd.py <command>`.

| Command | What it does |
| --- | --- |
| `init` | Creates `.env`. It never overwrites an existing one |
| `up` | Starts the site. The first run also sets it up |
| `configure` | Applies the access rules in `.env`: mode, registration code, allowed emails and team size |
| `accounts players.csv` | Creates players and teams from a list, and saves their passwords to a private file |
| `backup` | Saves accounts, challenges, files and scores to one zip file |
| `restore FILE --yes` | Replaces the site with a backup, after backing up what is there now |

These are the settings you are most likely to change. [`.env.example`](.env.example)
explains all of them.

| Setting | Default | Meaning |
| --- | --- | --- |
| `MODE` | `local` | `local` or `online` |
| `SITE_ADDRESS` | `localhost` | What players type after `https://` |
| `BIND_ADDRESS` | `127.0.0.1` | Which network can connect. The default is this computer only |
| `TEAM_SIZE` | `4` | Most players allowed in a team |
| `ALLOWED_EMAIL_DOMAINS` | `up.edu.ph` | Who can register online |
| `REGISTRATION_CODE` | Random | The code players need to register online |

Everything else happens in CTFd's admin panel: adding challenges, setting the start and
end time, resetting passwords and posting announcements.

![CTFd admin panel listing challenges with their category, points and visibility](docs/images/admin.png)

The guides give each step, what you should see, and what to do if you don't:

| Guide | Use it to |
| --- | --- |
| [Online setup](docs/guides/online-setup.md) | Put the site on a server with a domain and email |
| [Face-to-face setup](docs/guides/face-to-face-setup.md) | Choose a network, open the site to it and test it |
| [Accounts and teams](docs/guides/accounts-and-teams.md) | Register players, and help those who cannot sign in |
| [Writing challenges](docs/guides/writing-challenges.md) | Make file, web and pwn challenges and add them to CTFd |
| [Backup and restore](docs/guides/backup-and-restore.md) | Save an event, or move it to another computer |
| [Troubleshooting](docs/guides/troubleshooting.md) | Look up a problem by its symptom |

## Challenges

`examples/` has three working samples. Each comes with its source and a `solve.py` that
finds the flag.

| Sample | Category | Teaches | Players get |
| --- | --- | --- | --- |
| [Night Shift](examples/forensics-night-shift) | Forensics | Reading logs, Base64 | A file |
| [Staff Door](examples/web-staff-door) | Web | SQL injection | `http://<address>:8001` |
| [Guest List](examples/pwn-guest-list) | Pwn (binary exploitation) | Buffer overflow | `nc <address> 9001` |

To run the web and pwn samples:

```bash
cd examples
docker compose up -d --build --wait
python web-staff-door/solve.py
```

The last command prints `dfCTF{sample_quotes_open_doors}`.

**The sample flags are public, so do not use these challenges in a real event.** Copy the
folder to a private repository and write your own there.

## How it works

```mermaid
flowchart LR
  P[Players] -->|HTTPS| X
  P -->|challenge ports| G
  subgraph platform [Platform machine]
    X[Caddy proxy] --> C[CTFd]
    C --> D[(MariaDB)]
    C --> R[(Redis)]
  end
  subgraph challenges [Challenge machine]
    G[Gate] --> W[Web challenge]
    G --> B[Pwn challenge]
  end
```

- **Players reach only the proxy.** CTFd, the database and the cache have no open ports.
- **Nobody can claim the admin account.** CTFd makes whoever completes its setup page the
  administrator. Here the command line completes it before the site opens, and the proxy
  blocks that page.
- **Challenges get their own computer.** Players break into them on purpose, so they must
  not share a machine with accounts and flags. The samples also cannot reach the internet
  or the computer they run on. They can reach each other's public ports, as any player can.
- **A full room can sign in together.** CTFd limits sign-ins per network address, and a
  venue often shares one. A small plugin raises that shared limit and still slows down
  password guessing against a single account.
- **Pages load nothing from other sites.** Fonts and styles are stored here, so the site
  looks the same without internet.
- **CTFd itself is not modified.** [`compose.yaml`](compose.yaml) pins the official image,
  version 3.8.9. The changes are settings, a stylesheet and that plugin.

| Path | Contents |
| --- | --- |
| `compose.yaml` | The platform: proxy, CTFd, database and cache |
| `proxy/` | HTTPS, security headers and the block on the setup page |
| `scripts/dfctfd.py` | The organizer's command |
| `scripts/container/` | The part of that command that runs inside CTFd |
| `plugins/dfctfd_limits/` | The sign-in limits |
| `branding/` | Stylesheet, fonts, home page and rules |
| `examples/` | Sample challenges |
| `docs/` | Guides, screenshots and the [plan](docs/specs/event-platform.md) |
| `tests/` | Automated tests |

### Keep event data out of this repository

This repository is public. Real challenges, flags, player lists, backups and `.env`
belong somewhere private. `.gitignore` covers the usual places, but check `git status`
before every commit.

## Tests

```bash
python -m unittest -v tests.test_site
python -m unittest -v tests.test_examples
```

Both need Docker. They use their own names, ports and storage, so they do not touch a
site that is already running.

- `test_site` starts a temporary site and plays through an event: registration, email
  confirmation, 100 players signing in at once, a solve, a backup and a restore. It takes
  about five minutes on a laptop.
- `test_examples` builds the samples, solves each one, and checks what they can reach.

## Status

v0.1 passes its tests on one Windows laptop. It has not yet run on a real server, sent
email to real UP addresses, or hosted players on a venue network. **Rehearse on the
computer and network you will use before relying on it.**

| Version | Adds | Status |
| --- | --- | --- |
| v0.1 | A complete event, online or face-to-face | In testing |
| v0.2 | A full dfCTF theme with a Top players board | Planned |
| v0.3 | Launch Instance: a private copy of a challenge for each team | Planned |
| v1.0 | Load test, security review, rehearsal and event-day runbook | Planned |

## License

[Apache 2.0](LICENSE), the same license as CTFd. The fonts in `branding/fonts` use the
SIL Open Font License.
