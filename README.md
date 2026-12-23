# dfCTFd

The setup we use to host dfCTF capture-the-flag competitions for students at
the University of the Philippines Cebu. It runs [CTFd](https://github.com/CTFd/CTFd),
which handles accounts, teams, challenges and the scoreboard, and adds the parts
CTFd leaves to the organizer: HTTPS, safe first-time setup, access rules, backups,
dfCTF styling and sample challenges.

This is a student project. It is not an official University or CTFd project.

## Two ways to run an event

| | Online | Face-to-face |
| --- | --- | --- |
| Runs on | Rented servers | Computers at the venue |
| Players open | A public domain | An address on the event network |
| Accounts | Players register with a UP email and a code | Organizers create them beforehand |
| Needs internet | Yes | No, after the first download |

In both, players must sign in to see challenges, players or scores.

## Try it

You need [Docker](https://docs.docker.com/get-started/get-docker/) and Python 3.10
or newer.

```bash
git clone https://github.com/Llenoxinn/dfCTFd.git
cd dfCTFd
python scripts/dfctfd.py init
python scripts/dfctfd.py up
```

On Ubuntu, type `python3` instead of `python`.

Open <https://localhost> and sign in as `organizer` with the `ADMIN_PASSWORD` from
the new `.env` file. Your browser warns about the certificate because it was made
on your own computer. Only this computer can open the site until you change
`BIND_ADDRESS`.

## Guides

| Guide | Use it to |
| --- | --- |
| [Online setup](docs/guides/online-setup.md) | Put the site on a server with a domain |
| [Face-to-face setup](docs/guides/face-to-face-setup.md) | Host on a local network |
| [Accounts and teams](docs/guides/accounts-and-teams.md) | Register players and fix sign-in problems |
| [Writing challenges](docs/guides/writing-challenges.md) | Make file, web and pwn challenges |
| [Backup and restore](docs/guides/backup-and-restore.md) | Save an event or move it to another computer |
| [Troubleshooting](docs/guides/troubleshooting.md) | Find the fix for a symptom |

## How it fits together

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

- **The proxy is the only way in.** CTFd, the database and the cache publish no
  ports. CTFd's setup page, which makes whoever finishes it the administrator, is
  blocked at the proxy and completed from the command line.
- **Challenges run on their own machine.** Players are supposed to break into them.
  Each has no route to the internet, to the machine it runs on, or to other challenges.
- **CTFd is not modified.** The official image is pinned in [`compose.yaml`](compose.yaml).
  Styling is a stylesheet added through CTFd's theme header setting, and the one
  behavior change is a small plugin.

| Path | Contents |
| --- | --- |
| `compose.yaml` | The platform: proxy, CTFd, database, cache |
| `proxy/` | HTTPS and access rules |
| `plugins/dfctfd_limits/` | Lets a whole room sign in at once from one network address |
| `scripts/dfctfd.py` | The organizer's command: set up, accounts, backup, restore |
| `scripts/container/` | The part of that command that runs inside CTFd |
| `branding/` | Stylesheet, fonts, home page and rules |
| `examples/` | Three sample challenges, each with a solver |
| `tests/` | Plays through an event on a throwaway copy of the site |

## Never commit event data

This repository is public. Real challenges, flags, player lists, backups and `.env`
belong somewhere private. `.gitignore` covers the usual places, but check
`git status` before every commit. The flags in `examples/` are public, so never use
those challenges in a real event.

## Tests

```bash
python -m unittest -v tests.test_site
python -m unittest -v tests.test_examples
```

They need Docker and use separate names, ports and volumes, so they can run beside
a real site. GitHub runs both on every pull request.

## Versions

| Version | Adds | Status |
| --- | --- | --- |
| v0.1 | A complete event, online or face-to-face | In testing |
| v0.2 | A full dfCTF theme with a Top players board | Planned |
| v0.3 | Launch Instance: a private copy of a challenge per team | Planned |
| v1.0 | Load test, security review, rehearsal and event-day runbook | Planned |

## License

[Apache 2.0](LICENSE), the same license as CTFd. The fonts in `branding/fonts` use
the SIL Open Font License.
