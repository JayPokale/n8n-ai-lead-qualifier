# AI lead qualifier: an n8n workflow that sorts new enquiries for you

If your website form, ads or booking page bring in enquiries that someone reads one by one, this workflow does the first pass. Each new lead is scored by AI against your own idea of a good customer, saved to a table, and the hot ones are sent straight to Slack with a suggested first reply. Spam and duplicates never reach a person.

![The workflow in n8n](screenshots/workflow.png)

## The problem

Good leads go cold while they wait in an inbox next to SEO pitches, crypto spam, students asking for free help and the same person submitting the form twice. Whoever sorts them has to read every message, guess the budget and urgency, and remember to tell the right colleague. A day's delay on a hot lead is often the difference between winning and losing it.

## What it does

1. **Receives** each lead from any form that can send a webhook (Webflow, WordPress, Typeform, Tally, Jotform, your own site): name, email, company, website, budget, message.
2. **Cleans** the fields (trims spaces, lowercases the email) and stamps the time it arrived.
3. **Skips duplicates.** If the email is already in the table, the form gets `{"status": "duplicate"}` and nothing else happens.
4. **Qualifies with AI** against the business profile in the `Settings` node: what you sell, your ideal customer, and what you turn down. The AI returns a structured answer, never free text:
   - `label`: hot, warm, cold or spam
   - `score`: 0–100 fit
   - `service_needed`, `company_size`, `urgency` (now / this quarter / later / unknown)
   - `reason`: one sentence explaining the label
   - `suggested_reply`: a 2–3 sentence first reply, ready to edit and send
5. **Saves** every lead with its verdict to a table (an n8n Data Table here; Google Sheets, Airtable or a CRM in your setup).
6. **Answers the form** with the verdict, so a website can show a different thank-you message for each label.
7. **Alerts on hot leads only:** a Slack message with the score, budget, urgency, reason and suggested reply.

If the AI step fails three times in a row (an outage, a bad key), the lead is still saved, labelled `needs_review`, so nothing is lost.

## Test run

Eleven test submissions from fictional companies in the UK, US, Australia, Canada, Germany and nowhere at all. They include the cases that trip up simple rules: a small but genuine budget, a vague one-line question, two kinds of spam, a request the business declines (scraping personal contact details) and a repeat submission with different capitalisation. The expected label for each is in [`test/leads.json`](test/leads.json).

**Result: 11 of 11 labels correct, and 3 Slack alerts for the 3 hot leads.** The workflow was imported from the file in this folder and run twice from scratch; both runs scored 11/11. Full output: [`out/results.csv`](out/results.csv), [`out/alerts.json`](out/alerts.json).

| Lead | Company | Budget | Label | Score | Service needed | Why (AI's reason, shortened) |
|---|---|---|---|---:|---|---|
| L01 | Harbour Freight Ltd (UK) | £1,500 | **hot** | 92 | Automate supplier invoice data entry | 35-person firm, ~400 invoices a month retyped into Xero, budget set, wants to start this month |
| L02 | Bell Realty Group (US) | $800–1,200 | **hot** | 92 | Automated lead scoring and SMS alerts | 12-agent brokerage, manual lead sorting, budget stated, ASAP |
| L03 | Salt & Fern (AU) | — | warm | 55 | Automated weekly sales report to Slack | Real business with a clear need, but no budget and "next quarter" |
| L04 | BrightPath Marketing (CA) | $300 | warm | 55 | Daily competitor price collection | Real agency and a clear need, but the budget is below the $500 line |
| L05 | — | 0 | cold | 5 | Free n8n tutoring | Student asking for free lessons: on the decline list |
| L06 | — | — | cold | 20 | Chatbot pricing enquiry | No company, budget or need stated; too vague to act on |
| L07 | — | — | spam | 0 | none | Unsolicited SEO pitch |
| L08 | — | — | spam | 0 | none | Crypto "40% weekly returns" scam with a link |
| L09 | NordTech Components (DE) | €3,000 | **hot** | 92 | Extract invoices to ERP CSV | 60-person manufacturer, ~2,000 documents a month, budget and 6-week deadline |
| L10 | LeadMine | $200 | cold | 3 | Scrape personal contact details | Personal-data scraping is on the decline list |
| L11 | Harbour Freight Ltd (again) | £1,500 | duplicate | | | Same email as L01, different capitals: skipped before the AI step |

All companies, people and domains are made up for this demo.

The run for L01 in n8n's execution view, from the webhook to the Slack alert:

![A hot lead's run](screenshots/run-hot-lead.png)

One of the Slack alerts, exactly as sent:

```
🔥 Hot lead (score 92): Marcus Bell, Bell Realty Group (fictional)
Automated lead scoring and SMS alerts · budget $800-1,200 · now
Bell Realty Group is a real 12-agent brokerage with a repeated manual lead-qualification task, a stated budget of $800-1,200, and an ASAP timeline.
Suggested reply: Hi Marcus, thanks for reaching out about Bell Realty Group. Automating lead scoring and sending hot leads straight to your on-call agent by text is a good fit for what we build, so we can help you stop losing a day on manual qualification. Would you be free for a short call this week to walk through your website and Facebook ad lead flow?
```

The AI step for L01, with the lead going in on the left and the structured verdict coming out on the right:

![AI step input and output](screenshots/ai-step.png)

The leads table after the run:

![Leads table](screenshots/leads-table.png)

## Made for your business

Everything that makes the verdict yours lives in one `Settings` node, in plain sentences:

- **business**: what you sell
- **ideal_customer**: who a great lead is, including the budget line between hot and warm
- **we_decline**: work you turn down, so those leads come back cold instead of hot
- **alert_webhook_url**: where hot-lead alerts go

A recruitment agency, a dental clinic, a SaaS company and a wedding photographer would each get different labels for the same message, without touching the AI prompt.

Common changes, each a small job:

- Google Sheets, Airtable, HubSpot, Pipedrive or Zoho instead of the Data Table
- Email, Microsoft Teams, WhatsApp or SMS instead of Slack, or a different alert per label
- Enrichment before the AI step (company size from the website, country from the email domain)
- Auto-sending the suggested reply for warm leads, or holding it as a draft in Gmail or Outlook
- A daily summary of yesterday's leads

## Run it yourself

You need n8n (self-hosted or n8n Cloud) and an API key for an AI model, in your own account.

1. In n8n: **Workflows → Import from file** → [`workflow/lead-qualifier.json`](workflow/lead-qualifier.json).
2. **Data tables → Create** a table named `leads` with these columns (all text except `score`, which is a number): `name, email, company, website, budget, message, label, score, service_needed, company_size, urgency, reason, suggested_reply, received_at`.
3. Open the **AI model** node and create an OpenAI credential with your key. It is set to `gpt-5-mini`. The credential's Base URL field also takes other OpenAI-compatible endpoints (for example OpenRouter or a local model server).
4. Edit the **Settings** node: your business, ideal customer, what you decline, and your Slack incoming-webhook URL.
5. **Publish** the workflow and point your form's webhook at `https://<your-n8n>/webhook/new-lead` (JSON body with the six lead fields).

To repeat the test run against a local n8n (`http://127.0.0.1:5678`): leave `alert_webhook_url` as `http://127.0.0.1:8788/slack`, then run

```bash
python3 test/run_demo.py            # or: python3 test/run_demo.py <webhook URL>
```

It sends the 11 test leads, records the Slack alerts on port 8788, and writes `out/results.csv` and `out/alerts.json`. It needs Python 3.10+ and nothing else. Empty the `leads` table first, or every lead comes back as a duplicate.

**Test setup:** n8n 2.50.8 (self-hosted), AI step through an OpenAI-compatible endpoint running Claude Haiku, temperature 0. One lead takes about 5 seconds end to end.

## Limits of this demo

- Eleven leads is a small test. Borderline leads (a real business with a vague message) can move between warm and cold from run to run. Tighten `ideal_customer` with your own examples to make the line sharper.
- Duplicates are matched on email only.
- The AI judges only what the lead wrote. It doesn't look up the company, so a convincing fake gets the benefit of the doubt.
- The webhook has no authentication. In production, add a header secret or use n8n's Form Trigger, and a CAPTCHA on the form itself.
- Lead details are personal data. Keep the table in your own account, and delete leads you no longer need.

## Who built this

Jay Pokale. I build AI automations and data pipelines for small businesses (n8n, Make, Zapier, Python), at a fixed price, in your own accounts. Get in touch: [jaypokale.me/automation](https://jaypokale.me/automation)
