<div align="center">

# dfCTFd

**Host a capture-the-flag competition, online or in one room.**

The setup dfCTF uses for students at the University of the Philippines Cebu,
built on [CTFd](https://github.com/CTFd/CTFd).

[![Tests](https://github.com/Llenoxinn/dfCTFd/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Llenoxinn/dfCTFd/actions/workflows/test.yml)

[Quick start](#quick-start) ·
[Guides](#guides) ·
[Commands](#commands-and-settings) ·
[Challenges](#challenges) ·
[How it works](#how-it-works) ·
[Status](#status)

<img src="docs/images/home.png" width="800" alt="dfCTF home page with buttons to the challenges and the rules, and the time left in the event">

</div>

In a capture-the-flag (CTF) competition, teams solve security puzzles. Each solved puzzle
reveals a hidden text called a flag, which they submit for points.

CTFd provides the accounts, teams, challenges and scoreboard. This repository adds what an
organizer would otherwise work out alone:

- **Setup in two commands,** with HTTPS and random passwords
- **Rules for who can join:** a UP email and a code online, or accounts made by organizers
- **Backups** that can move an event to another computer
- **Sample challenges** for web, pwn and forensics, each with a solution
- **Step-by-step guides** for people who have never hosted an event

This is a student project, not an official University or CTFd project.

## What players see

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/challenges.png" alt="Challenge board grouped by category, with solved challenges outlined in green">
      <p><b>Challenge board.</b> Solved challenges get a green border.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/scoreboard.png" alt="Scoreboard with a chart of team scores over time and a ranked list of teams">
      <p><b>Scoreboard.</b> The Top players tab ranks people by the points they earned for their team.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/challenge.png" alt="A challenge with its description, a hint, a file to download and a box for the flag">
      <p><b>A challenge.</b> Read it, download the files, submit the flag.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/team.png" alt="Team page in light mode, with its place and points, a score chart, members, and solves by category">
      <p><b>Team page,</b> in light mode. Each player has one too.</p>
    </td>
  </tr>
</table>

<sub>The teams are made up, and most of the challenges are placeholders. Select a picture to enlarge it.</sub>

## Quick start

You need [Docker](https://docs.docker.com/get-started/get-docker/) and Python 3.10 or
newer. There are no Python packages to install. On Ubuntu, type `python3` instead of
`python`.

1. **Get the code.**

   ```bash
   git clone https://github.com/Llenoxinn/dfCTFd.git
   cd dfCTFd
   ```

2. **Create the settings file.** This makes `.env`, with random passwords in it.

   ```bash
   python scripts/dfctfd.py init
   ```

3. **Start the site.** The first time, this also downloads the images and sets up CTFd.

   ```bash
   python scripts/dfctfd.py up
   ```

   It ends with:

   ```text
   Setup finished. Sign in as organizer.
   The site is running.
   ```

4. **Sign in** at <https://localhost> as `organizer`, with the `ADMIN_PASSWORD` from `.env`.

> [!NOTE]
> Your browser warns about the certificate because your own computer made it. No other
> device can open the site until you change `BIND_ADDRESS`.

To stop the site and keep its data, run `docker compose stop`. If something fails, look up
the message in [Troubleshooting](docs/guides/troubleshooting.md).

## Two ways to host

`MODE` in `.env` picks one. Both need an account to see challenges, players or scores.

| | Online | Face-to-face |
| --- | --- | --- |
| `MODE` | `online` | `local` |
| Runs on | Rented servers | Computers at the venue |
| Players open | A public domain | An address on the event network |
| Accounts | Players register with a UP email and a code, then confirm the email | Organizers create them from a list |
| Without a UP email | An organizer creates the account | Same as everyone else |
| Needs internet | Yes | Only for the first download |
| Guide | [Online setup](docs/guides/online-setup.md) | [Face-to-face setup](docs/guides/face-to-face-setup.md) |

> [!IMPORTANT]
> An `up.edu.ph` address does not always show which campus someone is from. Give the
> registration code only to UP Cebu groups.

## Guides

Each guide gives the steps, what you should see, and what to do if you don't.

| Guide | Use it to |
| --- | --- |
| [Online setup](docs/guides/online-setup.md) | Put the site on a server with a domain and email |
| [Face-to-face setup](docs/guides/face-to-face-setup.md) | Choose a network, open the site to it and test it |
| [Accounts and teams](docs/guides/accounts-and-teams.md) | Register players, and help those who cannot sign in |
| [Writing challenges](docs/guides/writing-challenges.md) | Make file, web and pwn challenges and add them to CTFd |
| [Backup and restore](docs/guides/backup-and-restore.md) | Save an event, or move it to another computer |
| [Troubleshooting](docs/guides/troubleshooting.md) | Look up a problem by its symptom |

## Commands and settings

Run each command as `python scripts/dfctfd.py <command>`.

| Command | What it does |
| --- | --- |
| `init` | Creates `.env`. It never overwrites an existing one |
| `up` | Starts the site. The first run also sets it up |
| `configure` | Applies the access rules in `.env`: mode, registration code, allowed emails and team size |
| `accounts players.csv` | Creates players and teams from a list, and saves their passwords to a private file |
| `backup` | Saves accounts, challenges, files and scores to one zip file |
| `restore FILE --yes` | Replaces the site with a backup, after backing up what is there now |

<details>
<summary><b>Settings you are most likely to change</b></summary>
<br>

They are in `.env`. [`.env.example`](.env.example) explains all of them.

| Setting | Default | Meaning |
| --- | --- | --- |
| `MODE` | `local` | `local` or `online` |
| `SITE_ADDRESS` | `localhost` | What players type after `https://` |
| `BIND_ADDRESS` | `127.0.0.1` | Which network can connect. The default is this computer only |
| `TEAM_SIZE` | `4` | Most players allowed in a team |
| `ALLOWED_EMAIL_DOMAINS` | `up.edu.ph` | Who can register online |
| `REGISTRATION_CODE` | Random | The code players need to register online |

</details>

<details>
<summary><b>What to do in the admin panel</b></summary>
<br>

Add challenges, set the start and end time, reset passwords and post announcements.

<img src="docs/images/admin.png" width="800" alt="CTFd admin panel listing challenges with their category, points and visibility">

</details>

<details>
<summary><b>Update to a newer version</b></summary>
<br>

1. Make a backup: `python scripts/dfctfd.py backup`
2. Get the new version: `git pull`
3. Restart the site: `python scripts/dfctfd.py up`

An update never changes your settings, so a site made with v0.1 keeps its old look until
you choose `dfctf` in **Admin Panel → Config → Theme**.

</details>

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

> [!WARNING]
> The sample flags are public, so do not use these challenges in a real event. Copy the
> folder to a private repository and write your own there.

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
  version 3.8.9. The changes are settings, that plugin and a theme with only the pages
  dfCTF redesigns. CTFd provides the rest, including the challenge board.

<details>
<summary><b>What is in each folder</b></summary>
<br>

| Path | Contents |
| --- | --- |
| `compose.yaml` | The platform: proxy, CTFd, database and cache |
| `proxy/` | HTTPS, security headers and the block on the setup page |
| `scripts/dfctfd.py` | The organizer's command |
| `scripts/container/` | The part of that command that runs inside CTFd |
| `plugins/dfctfd_limits/` | The sign-in limits |
| `theme/` | Home, scoreboard, team and profile pages |
| `branding/` | Stylesheet, fonts, and the text of the home page and rules |
| `examples/` | Sample challenges |
| `docs/` | Guides, screenshots and the [plan](docs/specs/event-platform.md) |
| `tests/` | Automated tests |

</details>

<details>
<summary><b>Run the tests</b></summary>
<br>

```bash
python -m unittest -v tests.test_site
python -m unittest -v tests.test_examples
```

Both need Docker. They use their own names, ports and storage, so they do not touch a
site that is already running.

- `test_site` starts a temporary site and plays through an event: registration, email
  confirmation, 100 players signing in at once, a solve, a backup and a restore. It takes
  five to ten minutes on a laptop.
- `test_examples` builds the samples, solves each one, and checks what they can reach.

</details>

> [!CAUTION]
> This repository is public. Keep real challenges, flags, player lists, backups and `.env`
> somewhere private. `.gitignore` covers the usual places, but check `git status` before
> every commit.

## Status

| Version | Adds | Status |
| --- | --- | --- |
| v0.1 | A complete event, online or face-to-face | Done |
| v0.2 | dfCTF scoreboard, team and profile pages, with a Top players board | In testing |
| v0.3 | Launch Instance: a private copy of a challenge for each team | Planned |
| v1.0 | Load test, security review, rehearsal and event-day runbook | Planned |

The tests pass on one Windows laptop and on Ubuntu in GitHub Actions. The site has not yet
run on a real server, sent email to real UP addresses, or hosted players on a venue network.
**Rehearse on the computer and network you will use before relying on it.**

## License

[Apache 2.0](LICENSE), the same license as CTFd. The fonts in `branding/fonts` use the SIL
Open Font License. The charts use [Apache ECharts](theme/licenses/echarts-LICENSE.txt).
