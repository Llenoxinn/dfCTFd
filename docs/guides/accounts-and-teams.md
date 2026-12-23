# Accounts and teams

| Player | Online event | Face-to-face event |
| --- | --- | --- |
| Has a UP email | Registers with the code and confirms the email | Organizer creates the account |
| No UP email yet | Request form, then organizer creates the account | Organizer creates the account |

## Players who register themselves

Send eligible groups the site address and the `REGISTRATION_CODE` from `.env`. Players:

1. Select **Register** and enter a name, their UP email, a password and the code.
2. Open the confirmation email and select the link.
3. Create a team, or join one with its name and password.

A UP address may not show which campus someone is from. The code is what limits
registration to UP Cebu, so send it only to UP Cebu groups. If it leaks, change it in
**Admin Panel → Config → Registration Code**, and in `.env`.

## Players without a UP email

Make a form that asks only for what you need to check: name, a working email, and proof of
enrollment. After checking someone, create the account in one of two ways.

**One person:** **Admin Panel → Users → +**. Fill in the details and tick **Verified**.
Admins can add any address, even when registration is limited to UP emails.

**Many people:** use a list, as described next. Delete the form responses after the event.

## Create accounts from a list

Make a spreadsheet with these three columns and save it as CSV:

```csv
name,email,team
maria,maria@example.org,Null Pointers
jose,jose@example.org,Null Pointers
ana,ana@example.org,
```

- Players sign in with `name`, so keep it short. It must be unique.
- Leave `team` empty for someone who will choose a team later.
- The first person listed in a team becomes its captain.

Save it inside the `accounts` folder of this project, which Git ignores. Then:

```bash
python scripts/dfctfd.py accounts accounts/players.csv
```

**You should see** `Created 3 accounts. Passwords are in ...`. The new file has a password
for each player and each team. Give each player only their own row, and delete the file after
the event.

**If something in the list is wrong,** no accounts are created, and it names each line to fix:

| Message | Fix |
| --- | --- |
| the name ... is already used | Pick another name, or remove someone you already added |
| is not a valid address | Correct the email. A made-up one such as `maria@event.invalid` is fine for a local event |
| has 5 players. The limit is 4 | Split the team |
| Team ... already exists | Use a new team name, or leave `team` empty and let them join with the team's password |

## Common requests

| Request | What to do |
| --- | --- |
| "I forgot my password" | Online: **Forgot your password?** on the sign-in page. Otherwise: **Admin Panel → Users →** the player **→ Edit**, and type a new one |
| "The email never came" | Check spam, then open **Admin Panel → Users →** the player **→ Edit** and tick **Verified** |
| "We forgot the team password" | **Admin Panel → Teams →** the team **→ Edit**, and type a new one |
| "I joined the wrong team" | **Admin Panel → Teams →** the team, then remove the member |
| Someone is not eligible | **Admin Panel → Users →** the player **→ Edit**, and tick **Banned** |

Check who is asking before you change a password or team.

## Team size

The limit comes from `TEAM_SIZE` in `.env` and is 4 unless you change it. After changing it, run:

```bash
python scripts/dfctfd.py configure
```

This also resets the registration code, allowed email domains and visibility to match
`.env`. Challenges, accounts and scores stay as they are.
