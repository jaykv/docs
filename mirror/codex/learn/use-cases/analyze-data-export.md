---
name: Build a dashboard that stays up to date
tagline: Transform data into dashboards, just by asking
summary: Ask ChatGPT and the Data plugin to build interactive dashboards from
  your analysis and share it as an interactive Site
skills:
  - token: Data Warehouse Plugins
    description: Connect to your enterprise data warehouse like Databricks,
      Snowflake, Google BigQuery, and more.
  - token: Data
    url: https://openai.com/business/plugins/data/
    description: Gather source context, analyze and validate data, and build
      reusable reports, dashboards, charts, or notebooks.
bestFor:
  - Building an interactive dashboard from your enterprise data.
  - Keeping the dashboard current without manually checking the source data.
starterPrompt:
  title: Build a dashboard that stays up to date
  body: "@Data Create a dashboard tracking adoption of our product from
    installation and first use to ongoing activity and retention. Help us find
    where customers get stuck."
  suggestedEffort: medium
relatedLinks:
  - label: Data plugin
    url: https://chatgpt.com/plugins/Plugin_fc9843a6fb34819195d6c7802398a8a7
  - label: Sites documentation
    url: https://learn.chatgpt.com/docs/sites/publishing-and-sharing
  - label: Scheduled tasks
    url: https://learn.chatgpt.com/docs/automations
---

> For the complete documentation index, see [llms.txt](/llms.txt). Markdown versions of documentation pages are available by appending `.md` to the page URL.

## Introduction

Which marketing campaigns brought in customers who stuck around? Where do new users get stuck during onboarding? With the Data plugin in ChatGPT, you can turn your analysis into interactive dashboards that you share with your team on a recurring basis.

Start with a question in your own words, then follow up on what you find. Compare it with last month, and build an interactive dashboard your team can use to track progress. You can do it all in one conversation, without writing a SQL query or learning a new analytics tool.

## Get started with Data

If Data is available in your workspace, open **Plugins** in ChatGPT, find **Data**, and install it if needed. Start a chat with **@Data** and attach a spreadsheet or choose an available data source. Follow any prompts to connect or sign in.

If Data or a source is unavailable, ask your workspace admin to check access. Admins can follow [chapter 2: Connect your team’s data](https://developers.openai.com/training/walkthroughs/data-analysis/connect-your-data).

Check a familiar number against the source using the same dates and filters before relying on the analysis.

## Build the dashboard

Think about a meeting where your team looks at the same numbers every week. You can ask ChatGPT to build a dashboard so everyone can see what changed and decide what to follow up on.

Here is an example:



**Prompt:**

```text
@Data build an interactive dashboard from our sales data. For last quarter, show actual sales and target sales side by side for each region in a bar chart. Highlight the regions that missed target, show how far each fell short in dollars and as a percentage of its target, and list the largest dollar shortfall first. Add a filter so I can view all regions or just those that missed target.
```

<figure id="data-agent-chapter-4" class="scroll-mt-20">
  

[Create and share a dashboard](https://cdn.openai.com/devhub/videos-learn/data-agent/v1/create-a-dashboard.webm)


  

Chapter 4 of 5 in the [Data Agent training series](https://developers.openai.com/training/walkthroughs/data-analysis).


</figure>

## Share the dashboard

Before publishing, inspect the Site for data copied from the analysis and choose an audience authorized to see it. A visitor’s connected account controls live data access; it does not remove copied content already included in the Site.

When the dashboard is ready, ask ChatGPT to publish it to a Site and choose who can open it. In the video, the published dashboard uses a Google Sheet so a teammate can refresh the numbers. If your workspace supports that connection, share the Site with one teammate and have them try **Refresh now** using their own account.

- [Publish and share a Site](https://developers.openai.com/docs/sites/publishing-and-sharing)
- [See which data connections Sites supports and how viewer access works](https://developers.openai.com/docs/sites/data-and-connections)

## Take it further

**Annotate the dashboard**

Use annotation mode to point to the two elements you want to change.



**Prompt:**

```text
Add Q3 to the net sales card title and label the September peak on the monthly chart.
```

**Match the sales deck**



**Prompt:**

```text
Use the colors and fonts from the sales deck we made in this chat. Keep the chart labels readable.
```

**Set a Monday refresh**

Choose a threshold that matters to your team. This example uses 15%.



**Prompt:**

```text
Every Monday morning, check the connected sales sheet and refresh this dashboard. Flag missing records or any segment whose sales changed by more than 15% since the last check.
```