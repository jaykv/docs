---
name: Track bills, subscriptions, and spending
tagline: Review the last 30 days and stay ahead of anything unusual.
summary: Connect your financial accounts or email to ChatGPT Work to review your
  spending, track subscriptions, and get notified when something needs
  attention.
skills:
  - token: finances
    url: https://help.openai.com/en/articles/20001222
    description: Review connected spending, upcoming payments, recurring bills, and
      subscriptions in ChatGPT.
bestFor:
  - Understanding spending, savings, account growth, and upcoming bills.
  - Finding subscriptions and price increases in your email without connecting a
    bank account.
  - Read-only daily monitoring with a short report every two weeks.
starterPrompt:
  title: Check your finances
  body: "@Finances Check my finances for the last 30 days. Show me my spending,
    savings, account balances and growth, and anything unusual."
  suggestedEffort: low
relatedLinks:
  - label: Finances in ChatGPT
    url: https://help.openai.com/en/articles/20001222
  - label: Connect an email account
    url: https://help.openai.com/en/articles/20001494
  - label: Scheduled tasks in ChatGPT
    url: https://help.openai.com/en/articles/10291617
  - label: Plan a budget and schedule
    url: /codex/use-cases/plan-budget-and-schedule
---

> For the complete documentation index, see [llms.txt](/llms.txt). Markdown versions of documentation pages are available by appending `.md` to the page URL.

## Before you start

ChatGPT [Finances](https://help.openai.com/en/articles/20001222-finances-in-chatgpt) is available **only in the United States** on Free, Go, Plus, and Pro plans. You can use it on the web, iOS, and Android. Finances is not available in the desktop app.

If Finances is unavailable or you prefer to keep your bank accounts separate, you can [track bills and subscriptions through email](#track-bills-and-subscriptions-through-email).

To use the starter prompt, open **Finances** in ChatGPT, select **Get started**, and connect your financial accounts.

Finances is read-only. It can't move money, pay bills, cancel subscriptions, make trades, or change your account settings. Transactions may be missing or categorized incorrectly, so check anything unusual against your statements.

## What to expect

Start by asking for a review of the last 30 days, including changes to your spending and savings and anything unusual. Then ask for a daily check and a short report every two weeks.

### Example result

In the last 30 days, spending totaled $4,280, savings increased by $820, and combined cash and investment balances grew by $930. Dining increased compared with the previous month. An unfamiliar $42 charge and a possible duplicate subscription renewal need review.

As a follow-up, ask for daily alerts when something needs attention and a short report every two weeks. Connected financial accounts are read-only.




## Track bills and subscriptions through email

In ChatGPT, open **Settings** > **Plugins**, choose **Gmail** or **Outlook Email**, and connect the account where you receive bills and receipts. Available email apps depend on your plan, region, and workspace.

Try this prompt in ChatGPT Work to find monthly and annual subscriptions without connecting a bank account.



**Prompt:**

```text
Search my connected email from the past 13 months for recurring bills and paid subscriptions. Look for receipts, invoices, renewal notices, and cancellation confirmations.

List each service once. Show the amount, billing frequency, and next payment or renewal date. Flag price increases and renewals in the next two weeks. Link to the supporting emails, mark estimates, and list canceled subscriptions separately. Don't send messages or make changes.
```

Email can miss charges, and a renewal notice doesn't prove a payment went through. Check your bank or card statement to confirm a charge and the provider's billing page to confirm whether a subscription is still active.

## Take it further

**Set up daily monitoring**



**Prompt:**

```text
Check every day and only notify me when something needs my attention. Every two weeks, send me a short report.
```

**Find subscriptions you forgot about**



**Prompt:**

```text
@Finances Find recurring charges across my accounts and flag any subscriptions that increased in price or that I may no longer use.
```

**See where your money went**



**Prompt:**

```text
@Finances Break down my spending over the last 30 days and show me which categories changed most from the previous month.
```

**Check upcoming bills**



**Prompt:**

```text
@Finances Show me which bills and subscriptions are coming up in the next two weeks and flag anything unusual.
```

**Track your savings progress**



**Prompt:**

```text
@Finances Show me how my savings and account balances have changed over the last 30 days and flag anything that may affect my progress.
```

**Investigate an unfamiliar charge**



**Prompt:**

```text
@Finances Help me understand this charge, check whether it has appeared before, and tell me what I should verify.
```