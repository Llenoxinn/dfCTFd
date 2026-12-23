# Face-to-face setup

Hosts the site on a computer at the venue. Players join the same network and open an
address such as `https://192.168.1.50`. Nothing is reachable from the internet, and
nothing needs the internet once the images are downloaded.

> **Test on the real network at least a week before.** Many school networks stop
> devices from reaching each other, and only a test at the venue will tell you.

## What you need

- **A platform computer** for CTFd: 4 CPU cores, 8 GB of memory, plugged into power.
- **A second computer** for web and pwn challenges, if you have any. Players attack these
  on purpose, so do not run them beside CTFd.
- **A network** that lets devices connect to each other.

### Which network?

| Network | Works if |
| --- | --- |
| Your own router (recommended) | You set the password, and connect the host by cable |
| The organization's Wi-Fi | Whoever manages it confirms "client isolation" or "AP isolation" is off, and approves the event |
| A phone hotspot | Only for testing with a few people |

Anyone on the network can open the sign-in page. Only people with an account can see
challenges.

## 1. Prepare while you have internet

Install [Docker](https://docs.docker.com/get-started/get-docker/) and Python 3.10 or
newer. Then:

```bash
git clone https://github.com/Llenoxinn/dfCTFd.git
cd dfCTFd
python scripts/dfctfd.py init
python scripts/dfctfd.py up
```

On Ubuntu, type `python3` instead of `python`.

**You should see** `The site is running.` The first run downloads several images.

Open <https://localhost>, go past the certificate warning, and sign in as `organizer`
with the `ADMIN_PASSWORD` from `.env`. At this point only this computer can open the site.

Add your challenges and accounts now: [Writing challenges](writing-challenges.md),
[Accounts and teams](accounts-and-teams.md).

## 2. Give the computer a fixed address

Connect to the event network and find the address:

- Windows: `ipconfig`, then read **IPv4 Address**
- Ubuntu: `hostname -I`, then use the first one

It usually starts with `192.168.` or `10.`. In your router's settings, reserve it for this
computer. If the address changes during the event, every player loses the site.

## 3. Open the site to the network

In `.env`, change two lines to that address:

```ini
SITE_ADDRESS=192.168.1.50
BIND_ADDRESS=192.168.1.50
```

Then apply it:

```bash
python scripts/dfctfd.py up
```

**If it says the address is not available,** the computer is on another network or its
address changed. Repeat step 2.

On Windows, if a firewall message appears, allow Docker on this network.

## 4. Test from other devices

On a phone and a laptop connected to the event network, open `https://192.168.1.50`.

**You should see** a certificate warning, then the dfCTF page. The warning appears because
public certificates are not issued for private addresses. The connection is still
encrypted. Tell players beforehand which address to expect, and that they should accept
the warning for that address only.

**If the page never loads:**

1. Open the same address on the host itself. If that fails, the problem is the host: see
   [Troubleshooting](troubleshooting.md).
2. If the host can open it and others cannot, the network or the host's firewall is
   blocking it. Try your own router.

Then unplug the router from the internet and load the page again. It should look the same.

## 5. On the day

- Turn off sleep and automatic updates on the host.
- Set the start and end time in **Admin Panel → Config → Start and End Time**. The home page
  then shows a countdown.
- Make a backup before the start, every hour, and at the end, and copy each to a USB drive.
- Keep the second computer ready to take over:
  [Move to another computer](backup-and-restore.md#move-to-another-computer).

## Afterwards

Set both lines back so the site is private again, then run `up`:

```ini
SITE_ADDRESS=localhost
BIND_ADDRESS=127.0.0.1
```
