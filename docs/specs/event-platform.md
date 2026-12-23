# dfCTFd plan

Status: approved. v0.1 is released to `main`. v0.2 is built and tested. Neither has run on
a real server or event network yet.

## Goal

Host CTFs for students at University of the Philippines Cebu, who get little
exposure to these events, as a way to learn and explore outside academics. The
first event is planned for around February 2027. Branding is dfCTF only.

## Shape

- One repo, two ways to run it, chosen in `.env`:
  - **Online:** rented servers and a public domain.
  - **Local (face-to-face):** computers on the organization's network, not
    reachable from the internet, and playable with no internet connection.
- Both modes: only registered accounts can see challenges or play. Local events
  use accounts made in advance, since verification emails need internet.
- **Platform machine:** official CTFd image, MariaDB, Redis, HTTPS proxy.
- **Challenge machine:** everything players are meant to attack. Separate machine,
  so a break-in there does not expose accounts, scores or other flags.
- This public repo holds the platform. Challenges and flags live in a private repo.
- CTFd's source and stock theme are never edited. Our changes are a theme, plugins and config.

## Versions

Each version works by itself and is released with a tag. All are meant to be
ready before the first event.

| Version | What it adds |
| --- | --- |
| **v0.1 (MVP)** | A CTF that can be played end to end, in online or local mode: CTFd over HTTPS, dfCTF colors, file challenges, shared web challenges on the challenge server, backup and restore, automated tests |
| **v0.2** | dfCTF theme: event times on the home page, new team and profile pages, and a scoreboard with Teams and Top players tabs. The challenge board keeps CTFd's layout, and the score graph keeps CTFd's style with clearer colors |
| **v0.3** | Launch Instance: a private copy of a challenge and a unique flag per player or team |
| **v1.0** | Event-ready: load test, security review, full rehearsal, event-day runbook |

## Event guides

Very detailed: written so an organizer who has never used CTFd or Docker can run
the event alone. Every step gives the exact command or admin page, what should
appear, and what to do if it does not. Commands are run before they are documented.

| Guide | Covers | Version |
| --- | --- | --- |
| Setup: online | Server, domain, HTTPS, email, first admin | v0.1 |
| Setup: face-to-face | Two computers, network checks, router fallback, opening it to players | v0.1 |
| Accounts and teams | UP email sign-up, request form, accounts made in advance, password resets, teams of 4 | v0.1 |
| Writing challenges | File, web and pwn samples, testing by a second person, adding them to CTFd | v0.1 |
| Backup and restore | Before, during and after the event, moving to a spare machine | v0.1 |
| Launch Instance | Setup, limits, stuck instances, falling back to shared challenges | v0.3 |
| Event-day runbook | Roles and shifts; checklists for two weeks, one week, one day and one hour before, start, during, end and after | v1.0 |
| Troubleshooting | Symptom, cause and fix: site down, login or email problems, broken challenge, wrong flag, full disk, network blocked | v1.0, grows from v0.1 |
| Organizer playbook | Announcement messages, player rules, help desk, cheating reports, disputes, checking winners, deleting player data | v1.0 |

## Instance launcher candidates (v0.3)

Both keep Docker control out of CTFd. The final pick comes from running both
against the same challenge.

| | chall-manager | Whaley |
| --- | --- | --- |
| Licence | Apache-2.0 | MIT |
| How players use it | Button inside CTFd | Separate page linked from CTFd |
| Track record | Lists nine public events | None checked yet |
| Challenge format | Infrastructure as code | Docker Compose |
| Risk | Calls itself public beta; last tested on CTFd 3.8.8 | Small project |

## Rules

- Challenges, flags, exports, player data and `.env` never go in this repo.
- First-run setup is finished before the site is reachable by others, because
  CTFd lets whoever reaches an unfinished setup page create the admin account.
- Only HTTPS is public. CTFd's port, MariaDB and Redis are never published.
- No outside fonts, scripts or images.
- Follow docs.ctfd.io, and explain any difference from it.

## Decisions

1. ~~Teams or individuals~~ **Teams of up to 4.** A solo player makes a team of one.
2. ~~Who may register~~ **UP Cebu students only, two ways in:**
   - UP email: self-register with the registration code, then verify the email.
   - No UP email yet: request form, eligibility check, then an organizer creates
     the account. CTFd lets admins do this while the UP-only email rule is on.
3. ~~Categories~~ **All seven dfCTF categories**, so the challenge server must
   support both web (HTTP) and pwn (raw TCP) challenges.
4. **Load target:** 100 players, 25 full teams. An assumption, easy to change.

## Set later, not build decisions

- In CTFd's admin settings: start, end and freeze times, hints, points, team size.
- On the rules page: AI use, flag sharing, attacks on the platform.
- Before going online: budget, server provider, domain and email service. The
  build targets a plain Ubuntu server, so it is not tied to a provider.
