---
name: weekly-customer-summary
description: Turns a week of crew check-ins into a customer-ready weekly summary PDF (arrival and departure times, crew notes, before and after photos) for a franchise owner, and can run every Monday morning for all of the owner's accounts. Use whenever the owner asks for a weekly summary, weekly readout, before and after report or proof of service for a customer, asks to send customers their weekly summary, asks to set up or change the Monday summary run, or when the scheduled Monday run fires.
---

# Weekly customer summary

This skill belongs to the franchise owner using it. It reads the owner's own crew check-in pages (built by the crew check-in skill, titled "<Account> Check-In") and produces a one or two page summary PDF for each customer.

## Ground rules

- **The owner sends it, or decides that it sends.** Never email a customer unless the owner has told you to send summaries without review. Until then, prepare drafts.
- **Nothing goes to Vanguard on its own.** Copying the owner's Brand Services contact is the owner's choice. Mention it once when setting up and then leave it.
- **Do not invent anything.** A missing check-out stays "Not recorded". Never fill in a time or a photo.
- **No prices,** and never call the summary an audit or an inspection.

## Build a summary

Default week: the most recent full Monday to Sunday week, unless the owner names another.

1. **Find the page.** List the owner's artifacts and match "<Account> Check-In". For "all my accounts", take every page with that title pattern.
2. **Read the week.** From the page's saved records, read the `visits` records for the seven dates (one record per day, keyed `YYYY-MM-DD`, with `checkIn`, `checkOut`, `note`, and `before` / `after` photo lists whose entries each have an `id`). Download each listed photo. The page's settings block (`<script id="cfg">` in its HTML) has the business name, account name, address and scheduled days.
3. **Check for gaps** before building: a scheduled day with no check-in, a check-in with no check-out, a visit with no photos. When the owner is present, list the gaps and ask whether to fix them on the page first. On an unattended run, build the summary as it is and list the gaps in your report.
4. **Write `summary.json`** in the shape documented at the top of `scripts/build_summary.py`, with photo paths pointing at the downloaded files. Include a `message` only if the owner gave one or asked you to draft one.
5. **Build the PDF:** `python scripts/build_summary.py summary.json "<Account> - week of <Mon D>.pdf"` (needs `reportlab` and `pillow`). Look at the PDF once before handing it over.
6. **Hand over** the PDF with a two or three sentence email the owner can send with it.

If you cannot read a page's records from this session, ask the owner to open the page, tap **Copy the last 7 days**, paste the text here and attach the photos they want included. Build the same PDF from that.

## Monday morning run

When the owner asks to have summaries prepared every week:

1. **Collect the settings once.** For each account: the customer's email address, and whether to copy anyone. Ask one more question: prepare drafts for review (the default), or send without review. Save the answers in that account's check-in page records as `settings/summary`: `{"to": "...", "cc": "...", "send": "draft" or "auto"}`, so the weekly run can find them.
2. **Create one scheduled task** with this session's scheduling tool, Mondays early morning in the owner's time zone, with a prompt that stands on its own: "Use the weekly customer summary skill to build last week's summary for every crew check-in page I own and deliver each one according to its saved settings." Tell the owner in one sentence that it is set and when it runs. If no scheduling tool is available here, say so; the owner can still ask for summaries by hand each Monday.
3. **Each run:** for every check-in page, build last week's PDF. Then:
   - Email connected and `send` is `draft`: create a draft to the saved address with the PDF attached. Do not send.
   - Email connected and `send` is `auto`: send it, unless the week has a gap. A week with a gap always becomes a draft so the owner sees it first.
   - No email connected, or no saved address: keep the PDF for the owner.
   - No check-ins at all that week: do not build or send anything for that account. Report it.

   End the run with a short report: which accounts were drafted, sent or skipped, and every gap found.
