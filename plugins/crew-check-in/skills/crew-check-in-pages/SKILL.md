---
name: crew-check-in-pages
description: Builds a franchise owner's own crew check-in page for a customer account, where the crew taps Check in and Check out from a phone and adds before and after photos. Use whenever the owner pastes a "Use the crew check-in skill" request copied from their Vanguard account brief, asks to create or set up a crew check-in page, asks for a QR code or closet sign for one, asks how to share a check-in page with their crew, or asks to change one.
---

# Crew check-in pages

This skill belongs to the franchise owner using it. It builds a page in the owner's own Claude account for one customer location. The crew uses it to record when they arrived, when they left, and before and after photos. The page also has a Weekly summary view that shows the week the way the customer will see it.

## Ground rules

The owner runs an independent business and this is their tool, not Vanguard's.

- **The data is the owner's.** Nothing here sends anything to Vanguard, Brand Services or the customer. Never add a notification, an automatic email or a schedule to a page.
- **Optional, and the owner's to change.** If the owner wants the page to work differently, change it for them.
- **Plain words.** Say "check-in page" and "weekly summary". Never call any of it an audit or an inspection. Owners and crews are not technical, so skip words like database, capability or JSON.
- **No prices.** Never put contract value, pricing or pay on a page.
- **Private until the owner shares it.** Only the owner decides who can open a page.

## Create a check-in page

### What the owner gives you

Usually a request copied from the "Create crew check-in" button on their Vanguard account brief:

```
Use the crew check-in skill to create a check-in page for this account.

Account: Sample Office
Address: 100 Main St, Springfield, OH 45502
Cleaning days: Mon, Wed, Fri (3x per week)
Time: After 6:00 PM
Areas:
- Lobby and reception
- Offices
Account reference: 001XXXXXXXXXXXX
```

The owner may also name an account in their own words, or paste several requests at once (treat each "Account:" block as its own page). Only the account name is required. If the address, days or areas are missing, build the page without them rather than quizzing the owner.

### Steps

1. **Check for an existing page.** List the owner's artifacts and look for one titled "<Account> Check-In". If it exists, give the owner its link instead of building a second one. To change it, see "Change a page".
2. **Get the business name once.** If you do not know the owner's business name, ask one time and reuse it. It shows at the top of the page.
3. **Build the page from the template.** Copy `assets/checkin-page.html` to a new file named after the account (for example `sample-office-check-in.html`). Change only two things:
   - the `<title>`: `<Account> Check-In`
   - the settings block `<script type="application/json" id="cfg">`: fill `business`, `account`, `address`, `days` (three-letter names: Mon, Tue, Wed, Thu, Fri, Sat, Sun), `frequency`, `time`, `areas` (a list) and `ref` (the Account reference). Use an empty string or empty list for anything not given. Keep it valid JSON and write any `<` in a value as `<`.

   Leave the rest alone. The template has been tested on phones, and every page working the same way is what keeps it easy for a crew.
4. **Publish it as its own artifact** with storage turned on for records and for photos, and photo upload open to people the page is shared with. With the Artifact tool that is `capabilities: {"db": {}, "assets": {"upload": "interact"}, "user": {}}`. Read your session's own guidance on artifact capabilities before the first publish. If the storage calls there differ from the template's `claude.use("db")`, `claude.use("assets")` and `claude.use("user")`, adapt those calls and nothing else.

   If this session cannot give a page storage that lasts, stop and tell the owner plainly that the check-in page cannot be built from here. Do not publish a page that forgets check-ins when it is closed.
5. **Check it once.** Confirm the page's `visits` records can be read back (an empty list is right for a new page).
6. **Make a closet sign.** A one-page PDF with the account name, "Scan to check in", and a QR code of the page link (`pip install segno` or `qrcode`). The owner posts it where the crew will see it on arrival, such as inside the cleaning closet. Scanning is optional: opening the link any other way works the same.
7. **Hand over** the link and the sign, then tell the owner the three things left to do, in this order and this briefly:
   1. **Save the link on the Vanguard account brief.** Go back to the account, paste the link in the box and save. The account then shows "Open crew check-in" and "View weekly summary". This shares only the link, not what the crew records.
   2. **Share the page with the crew lead.** Open the page, choose Share, and invite the crew lead's email with permission to use the page (not only view it). The crew lead needs a Claude account, and a free one is enough. One person per crew is all it takes.
   3. **Post the sign** at the location, or text the crew lead the link.

### How the crew uses it (so you can answer questions)

- Open the page on a phone, by scanning the sign or tapping the link. Tap **Check in** on arrival and **Check out** when leaving.
- Add before and after photos then or later. The day picker reaches past days for photos or times that were missed, and "Forgot to tap? Enter the times" fixes times.
- A night clean that runs past midnight stays on the day it started. Times are the phone's local time.
- **Weekly summary** tab: the week's arrival and departure times, notes and photos, with anything missing listed at the top. Adding `#week` to the page link opens straight to it.
- Someone who can only view the page sees the weekly summary and cannot check in.

If the crew lead can open the page but cannot check in or add photos, the page was shared view-only. Have the owner raise the crew lead's permission in Share.

## Change a page

When the schedule, the areas or the business name change, update the settings block (or the page itself, if the owner wants different behavior) and publish again to the same page, so the link, the sign and every saved check-in stay as they are. Never create a second page for an account that has one, and never clear saved records unless the owner asks for exactly that.
