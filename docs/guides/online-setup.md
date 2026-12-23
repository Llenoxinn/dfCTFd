# Online setup

Puts the site on a rented server at a public address such as `ctf.example.org`.
Do this at least two weeks before the event, so there is time to fix email delivery.

> **Not yet rehearsed on a real server.** Steps 4 to 7 are tested automatically on
> every change. Steps 1 to 3 and 8 depend on your provider and are checked in the
> v1.0 rehearsal. Write down anything that differs.

## What you need

| Item | Details |
| --- | --- |
| Platform server | Ubuntu 24.04, 4 CPU cores, 4 GB of memory or more. CTFd [recommends](https://docs.ctfd.io/docs/deployment/installation) 4 cores and 2 GB for itself. |
| Challenge server | A second one, only if you have web or pwn challenges. See [Writing challenges](writing-challenges.md). |
| Domain | One you can add DNS records to |
| Email provider | One that gives you an SMTP server, username and password |

In this guide, replace `ctf.example.org` with your address and `203.0.113.10` with
your server's IP address.

## 1. Point the domain at the server

At your domain provider, add an **A record**: name `ctf`, value `203.0.113.10`.

Check from your own computer:

```bash
nslookup ctf.example.org
```

**You should see** your server's IP address. **If not,** wait. New records can take
an hour. Do not go past step 6 until this works, because the HTTPS certificate needs it.

## 2. Open the right ports

In your provider's firewall page, allow incoming:

| Port | From | For |
| --- | --- | --- |
| 22 | Your own IP address | Managing the server |
| 80 and 443 | Everywhere | The site |

Block everything else. Use the provider's firewall, not only `ufw`: Docker opens its
published ports [ahead of `ufw` rules](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

## 3. Install Docker and get the code

Connect with `ssh`, then install Docker by following
[Docker's Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/). Then:

```bash
sudo docker run --rm hello-world
git clone https://github.com/Llenoxinn/dfCTFd.git
cd dfCTFd
```

**You should see** "Hello from Docker!" from the first command.

If `docker` only works with `sudo`, also put `sudo` before the `python3` commands below.

## 4. Create the settings file

```bash
python3 scripts/dfctfd.py init
```

**You should see** `Created .../.env`. **If it says the file already exists,** nothing
was changed, and your earlier settings are still there.

Open it with `nano .env` and change these lines:

```ini
MODE=online
SITE_ADDRESS=ctf.example.org
BIND_ADDRESS=0.0.0.0
ADMIN_EMAIL=you@example.org
ALLOWED_EMAIL_DOMAINS=up.edu.ph
MAIL_SERVER=smtp.your-provider.example
MAIL_PORT=587
MAIL_USEAUTH=true
MAIL_USERNAME=your-username
MAIL_PASSWORD='your-password'
MAIL_TLS=true
MAILFROM_ADDR=ctf@example.org
```

Save with `Ctrl+O`, `Enter`, then `Ctrl+X`. Leave the long random values alone.

`ALLOWED_EMAIL_DOMAINS` must match what comes after the `@` in your students' addresses.
For more than one, separate them with commas: `up.edu.ph,example.edu`.

## 5. Copy the passwords somewhere safe

Save `ADMIN_PASSWORD` and `REGISTRATION_CODE` from `.env` in a password manager.

## 6. Start the site

```bash
python3 scripts/dfctfd.py up
```

The first start downloads several images. **You should see:**

```
Access rules applied for online mode.
Setup finished. Sign in as organizer.
The site is running.
```

**If it says `MODE=online also needs these in .env`,** fill in the names it lists and
run the command again.

Open `https://ctf.example.org`. **You should see** the dfCTF home page with no browser
warning. **If there is a warning or no page,** see [Troubleshooting](troubleshooting.md).

## 7. Check it as a player

1. In a private browser window, register with a real UP email and the registration code.
2. Open the email and select the link. **Check the spam folder too.** If it landed there,
   set up the SPF and DKIM records your email provider describes, and test again.
3. Sign in and create a team.
4. In another private window, try a non-UP email. **You should be refused.**

Test with two or three people's real UP addresses before announcing anything.

## 8. Set the event time

New challenges are visible to signed-in players as soon as you make them visible, unless
a start time is set. In **Admin Panel → Config → Start and End Time**, set the start
and end, and a freeze time if you want one. Check the time zone shown on the page. The home
page then shows both times and a countdown, in each player's own time zone.

## Before you announce it

- [ ] Backup made and copied off the server: [Backup and restore](backup-and-restore.md)
- [ ] Start and end times set
- [ ] Rules page read and edited: **Admin Panel → Pages → Rules**
- [ ] Every challenge solved by someone who did not write it
- [ ] Registration code sent only to the groups that should have it
