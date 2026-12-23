# Troubleshooting

Run commands from the `dfCTFd` folder. On Ubuntu, type `python3` instead of `python`.

## Look here first

```bash
docker compose ps
```

**You should see** `proxy`, `ctfd`, `db` and `cache`, each `Up` and `(healthy)`. For one
that is not, read its last messages:

```bash
docker compose logs --tail 50 ctfd
```

Replace `ctfd` with the service you are checking.

## The site does not open

| What you see | Likely cause | Fix |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` or `failed to connect to the docker API` | Docker is not running | Open Docker Desktop, or run `sudo systemctl start docker` |
| `port is already allocated` or `address already in use` | Another program uses port 80 or 443 | Close it, or set `HTTP_PORT` and `HTTPS_PORT` in `.env`. Players then add the port: `https://192.168.1.50:8443` |
| `cannot assign requested address` | `BIND_ADDRESS` is not this computer's address | Find the current address and update `.env` |
| Works on the host, not on other devices | Network isolation or a firewall | [Test from other devices](face-to-face-setup.md#4-test-from-other-devices) |
| Blank page | The address typed is not `SITE_ADDRESS` | Use exactly what is in `.env`, or change it and run `up` |
| Certificate warning on a public domain | DNS does not point here, or port 80 or 443 is blocked | Check both, then `docker compose restart proxy` and read `docker compose logs proxy` |
| Certificate warning on `localhost` or an IP address | Normal | Accept it |
| `Setup is disabled here` | The first run did not finish | `python scripts/dfctfd.py up` |
| 502 error | CTFd stopped or is starting | Wait a minute, then `docker compose restart ctfd` |

## Players cannot sign in or register

| What you see | Fix |
| --- | --- |
| `Too many requests` | Wait ten seconds without retrying. If it affects the whole room, raise `SHARED_LIMITS` in `plugins/dfctfd_limits/__init__.py` and run `docker compose restart ctfd` |
| Wrong password | Set a new one: [Common requests](accounts-and-teams.md#common-requests) |
| Confirmation email missing | Tick **Verified** for that player now, then test delivery: open your own page in **Admin Panel → Users** and select the envelope |
| `registration code` error | Send them the current code. Capital letters do not matter |
| Email refused | The domain is not in `ALLOWED_EMAIL_DOMAINS`. Create the account yourself |
| No registration form | `MODE=local`. Organizers create the accounts |

## Challenges

| Problem | Fix |
| --- | --- |
| Players see no challenges | They need a team, the start time must have passed, and the challenge must be visible |
| Correct flag refused | Compare it with the challenge's **Flags** tab, including spaces and capitals. After fixing it, tell everyone |
| One challenge is down | On the challenge machine: `docker compose restart <service>` |
| All web and pwn challenges are down | On the challenge machine: `docker compose restart gate` |
| A challenge is broken for everyone | Hide it in **Admin Panel → Challenges**, announce it, fix it, and test before showing it again |

## Stop play for a moment

**Admin Panel → Config → Pause** stops flag submissions while you fix something. Players
can stay signed in. Announce it in **Admin Panel → Notifications**.

## The computer is full or slow

```bash
docker stats --no-stream
docker system df
```

`docker image prune` removes unused images safely. **Never run** `docker compose down -v` or
`docker volume prune` on a real event. They delete accounts, challenges and scores.

## Nothing works and time is short

Move to the spare computer with your latest backup:
[Move to another computer](backup-and-restore.md#move-to-another-computer).
