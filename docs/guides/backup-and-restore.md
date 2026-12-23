# Backup and restore

A backup is one zip file with everything in CTFd: accounts, teams, challenges, uploaded
files, submissions, scores and settings.

**Treat it like a password.** It contains every flag and player email. Never upload it
to this repository or a public link.

## Make a backup

```bash
python scripts/dfctfd.py backup
```

**You should see** `Saved .../backups/dfctfd-<date>-<time>.zip`. Players can keep playing
while it runs.

Copy the file to another device. A backup on the same computer is lost with that computer.

| When | Why |
| --- | --- |
| After adding challenges | They take the longest to redo |
| An hour before the start | A clean copy with every account |
| Every hour during the event | You lose at most an hour of scores |
| Right after the end | The official result |

Keep `.env` safe separately. It is not in the backup.

## Restore a backup

This **replaces everything** on the site with what is in the backup.

```bash
python scripts/dfctfd.py restore backups/dfctfd-20270213-080000-000000.zip --yes
```

What happens:

1. The file is checked. A damaged file stops here, and nothing changes.
2. The current site is backed up, in case you change your mind.
3. The site closes to players, the backup is loaded, and the site opens again.

**You should see** `Restored. Sign in with the accounts from the backup.` The admin password
is now the one from when that backup was made.

**If it says the restore failed,** the site stays closed so nobody plays on half-loaded
data. Restore the backup it saved in step 2, or another one.

## Move to another computer

Use this when a host fails, or to move from your laptop to a server.

1. On the new computer, install Docker and Python, clone this repository, and copy the
   backup into its `backups` folder.
2. Run `python scripts/dfctfd.py init` and set `MODE`, `SITE_ADDRESS`, `BIND_ADDRESS` and
   the email settings in the new `.env`. You do not need the old one.
3. Run the `restore` command above.
4. If the mode, registration code or allowed email changed, run
   `python scripts/dfctfd.py configure`.
5. Sign in and check the scoreboard, one challenge and one player account.
6. Point the domain at the new server, or tell players the new address.

Turn off the old site first. Otherwise some players may keep submitting there, and those
scores are not copied over.

**Practice this once before the event,** and write down how long it takes.

## Test a backup

A backup you have never restored is a guess. Restore your latest one on another computer
before the event, sign in as a test player, and submit a flag.
