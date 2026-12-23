# Writing challenges

Real challenges and flags go in a **private** repository. Copy the `examples` folder there
as a starting point. Never use the samples in a real event, because their flags are public.

## Try the samples

```bash
cd examples
docker compose up -d --build --wait
```

| Sample | What it teaches | Open it with |
| --- | --- | --- |
| Night Shift | Reading logs, Base64 | `files/access.log` |
| Staff Door | SQL injection | <http://localhost:8001> |
| Guest List | Buffer overflow | `nc localhost 9001` |

Each folder has a `solve.py` that prints the flag. Run one, for example:

```bash
python web-staff-door/solve.py
```

**You should see** `dfCTF{sample_quotes_open_doors}`. Stop the samples with `docker compose down`.

## What is in a challenge folder

| File | Purpose |
| --- | --- |
| `challenge.yml` | Name, category, description, points, flag, hints and files, in the format of CTFd's own [ctfcli](https://github.com/CTFd/ctfcli) |
| `solve.py` | Proof that it can be solved |
| `Dockerfile` and source | Only for challenges that run on a server |

## Make a file challenge

Players download something and find the flag inside. These need no challenge machine, so
they are the easiest to run.

1. Copy `forensics-night-shift` and rename the folder.
2. Replace the file in `files/`.
3. Edit `challenge.yml`: name, description, points, flag and file name.
4. Rewrite `solve.py` and run it.
5. Search the files for the flag. If a plain text search finds it, so will players.

## Make a web or pwn challenge

1. Copy `web-staff-door` or `pwn-guest-list`, rename it, and change the code and flag.
2. In `compose.yaml`, copy the `staff-door` service and its network, and rename both.
3. Pick an unused port. Add it to `ports` under `gate`, add the new network under the gate's
   `networks`, and add the service name to its `depends_on`.
4. In `gate.conf`, copy a `server` block and change the port and service name.
5. Run `docker compose up -d --build --wait`, then `docker compose restart gate`.
6. Run your `solve.py`.

The samples already limit what a solved challenge can do. Keep these when you copy them:

| Setting | Why |
| --- | --- |
| `read_only`, and the database opened read-only | One team cannot change the challenge for another |
| `internal` network with an `isolated` gateway | A player who breaks in cannot reach the internet or the host. They can still open the other challenges' public ports, as every player can |
| `cap_drop`, `no-new-privileges`, `USER nobody` | Breaking in gives as little power as possible |
| `mem_limit`, `cpus`, `pids_limit` | One player cannot freeze everything |

Everyone shares the same copy, so a challenge must not let players delete or change
anything others need. Private copies per team are planned for v0.3.

## Put them on the challenge machine

This is a different computer from the one running CTFd, with none of its passwords,
backups or `.env`.

1. Install Docker there and copy your private repository to it.
2. Start the challenges and accept connections from other devices:

   ```bash
   CHALLENGE_BIND=0.0.0.0 docker compose up -d --build --wait
   ```

   In Windows PowerShell, run `$env:CHALLENGE_BIND="0.0.0.0"` first, then the rest.
3. In the firewall, allow only the challenge ports from players.
4. Set `connection_info` in each `challenge.yml` to the real address, for example
   `http://chal.example.org:8001` or `nc 192.168.1.51 9001`.
5. From a player's device, run each `solve.py` with that address:
   `python solve.py chal.example.org 8001`

## Add them to CTFd

**By hand:** **Admin Panel → Challenges → +**. Fill in the form from `challenge.yml`, add the
flag, files and hints, and leave **State** as hidden until you are ready.

**All at once, with ctfcli:**

ctfcli is CTFd's own tool. These steps run it with
[uv](https://docs.astral.sh/uv/getting-started/installation/), so install that first.

1. In CTFd, sign in as an organizer and open **Settings → Access Tokens**. Create a token and
   copy it. It can do anything you can, so treat it like your password.
2. In your private challenge repository, create the file `.ctf/config`:

   ```ini
   [config]
   url = https://ctf.example.org
   access_token = paste-the-token-here

   [challenges]
   my-first-challenge = my-first-challenge
   my-second-challenge = my-second-challenge
   ```

   Under `[challenges]`, write each **folder name** on both sides. For a site on `localhost` or
   an IP address, also add `ssl_verify = False` under `access_token`.
3. Add `.ctf/config` to that repository's `.gitignore`, so the token is not committed.
4. Add the challenges:

   ```bash
   uvx --from ctfcli ctf challenge install
   ```

   **You should see** an `Installing '...'` line for each challenge. **If it says
   `could not be found`,** a folder name is wrong. ctfcli still prints
   `Success! All challenges installed!` in that case, so check the lines above it.
5. After editing a challenge, update CTFd with `uvx --from ctfcli ctf challenge sync`.
6. Open **Admin Panel → Challenges**, check each one, then make it visible.

## Before players see it

- [ ] Someone who did not write it solved it from the description alone
- [ ] They said how long it took and where they got stuck
- [ ] The flag was accepted in CTFd, and a wrong one was refused
- [ ] The solver works from a player's device, not only from the server
- [ ] The files, image and page source do not give the flag away
- [ ] Points match its difficulty compared with the others
