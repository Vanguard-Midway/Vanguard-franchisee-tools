# Vanguard franchisee tools

Optional tools for Vanguard Cleaning Systems franchise owners. They run in your own Claude account. What your crew records stays with you.

## What is included

**Crew check-in** (one plugin, two skills)

- `crew-check-in-pages` builds a check-in page for an account you service. Your crew taps Check in and Check out from a phone and adds before and after photos. The page includes a printable crew sign with its QR code, and its link is saved back on your Vanguard account brief for you.
- `weekly-customer-summary` turns a week of check-ins into a PDF for your customer, and can prepare it every Monday.

## Add it to Claude (one time)

You need a paid Claude account.

1. In Claude, open **Customize** in the left sidebar, then the **Plugins** tab.
2. Click **Add**, then **Add marketplace**, then **Add from a repository**.
3. Enter this repository as `Vanguard-Midway/Vanguard-franchisee-tools`.
4. Add the **crew-check-in** plugin.

Then open your Vanguard account brief, press **Create crew check-in** on an account, copy the request and paste it into a new chat in Claude. Claude builds the page, gives you its link, and saves the link on the brief so the account shows **Open crew check-in**, **View weekly summary** and **Crew sign**.

## For Vanguard: publishing an update

1. Change the files under `plugins/crew-check-in/skills/`.
2. Raise `version` in `plugins/crew-check-in/.claude-plugin/plugin.json` (for example 1.0.0 to 1.0.1).
3. Add a line to the change log below, then commit to the main branch.

Do not add anything to this repository that reads Vanguard's Salesforce or contains customer data. This repository is public.

## Change log

- 1.1.0: the crew sign (QR code) is now a tab on the check-in page instead of a separate file, and the page link is saved on the account brief automatically.
- 1.0.1: test update to confirm installed copies refresh. No change to how the skills work.
- 1.0.0: first version. Check-in pages with a weekly summary view, closet QR sign, weekly customer summary PDF and Monday run.
