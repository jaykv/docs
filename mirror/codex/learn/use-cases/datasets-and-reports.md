---
name: Analyze datasets and ship reports
tagline: Build analysis and reports from your data, just by asking
summary: Use ChatGPT and the Data plugin to connect to data, ask business
  questions, and produce a report or dashboard with supporting charts and
  visualizations.
skills:
  - token: Data Warehouse Plugins
    description: Connect to your enterprise data warehouse like Databricks,
      Snowflake, Google BigQuery, and more.
  - token: Data
    url: https://openai.com/business/plugins/data/
    description: Gather source context, analyze and validate data, and build
      reusable reports, dashboards, charts, or notebooks.
  - token: $spreadsheets
    description: Inspect CSV, TSV, and Excel files, check formulas and joins, and
      create reviewable tables or charts.
bestFor:
  - Ground answers in your company’s data across connected warehouses, BI tools,
    and business applications.
  - "Dashboards: Build interactive dashboards to monitor performance, explore
    trends, and investigate your business."
  - "Reports: Turn findings into business reviews, reports, and presentations
    with clear takeaways and supporting evidence."
starterPrompt:
  title: Turn data into a source-backed report
  body: "@Data Diagnose why weekly active users changed last week. Identify likely
    drivers, compare against prior periods, and recommend the next checks."
  suggestedEffort: medium
relatedLinks:
  - label: Data plugin
    url: https://chatgpt.com/plugins/Plugin_fc9843a6fb34819195d6c7802398a8a7
  - label: Workspace setup
    url: https://help.openai.com/en/articles/20001518-using-the-data-plugin-in-chatgpt-work-and-codex
  - label: Dashboard guide
    url: /use-cases/analyze-data-export
---

> For the complete documentation index, see [llms.txt](/llms.txt). Markdown versions of documentation pages are available by appending `.md` to the page URL.

## Introduction

Which marketing campaigns brought in customers who stuck around? Where do new users get stuck during onboarding? With the [Data](https://openai.com/business/plugins/data/) plugin in ChatGPT, you can explore questions like these using your company’s data, without waiting for the next report.

Start with a question in your own words, then follow up on what you find. If fewer customers are finishing onboarding, ask ChatGPT to pinpoint the step with the biggest drop, compare it with last month, and build an interactive dashboard your team can use to track progress. You can do it all in one conversation, without writing a SQL query or learning a new analytics tool.

## Get started with Data

If Data is available in your workspace, open **Plugins** in ChatGPT, find **Data**, and install it if needed. Start a chat with **@Data** and attach a spreadsheet or choose an available data source. Follow any prompts to connect or sign in.

If Data or a source is unavailable, ask your workspace admin to check access. Admins can follow [chapter 2: Connect your team’s data](https://developers.openai.com/training/walkthroughs/data-analysis/connect-your-data).

Check a familiar number against the source using the same dates and filters before relying on the analysis.

## Define your use case

Start with a decision your team needs to make. For example, a sales manager planning the next team meeting wants to know which regions missed their targets.

Attach a spreadsheet with each region’s sales and target for last quarter. Then ask the Data plugin in ChatGPT:



**Prompt:**

```text
Which regions missed their sales targets last quarter, and by how much? Show actual sales and targets side by side in a chart.
```

**Example result:** In this fictional example, the West region had the largest shortfall. Sales reached $900,000 against a $1 million target, a 10% gap. The manager can share the chart and ask a follow-up: “Which products accounted for most of the gap in the West?”

<figure id="data-agent-chapter-3" class="scroll-mt-20">
  

[Ask a question and explore the answer](https://cdn.openai.com/devhub/videos-learn/data-agent/v1/ask-a-question.webm)


  

Chapter 3 of 5 in the [Data Agent training series](https://developers.openai.com/training/walkthroughs/data-analysis).


</figure>

## Create and share a report

Ask ChatGPT to turn the analysis into a report your team can review:



**Prompt:**

```text
@Data Create a report summarizing which regions missed their sales targets, the size of each gap, the supporting chart, and the questions we should investigate next. Include links to the sources.
```

Review the figures and caveats, then ask ChatGPT to put the report in a Page in Space. Open **Share**, choose who can access it, and check that recipients can also open any linked source files.

<figure id="data-agent-chapter-5" class="scroll-mt-20">
  

[Share a report with your team](https://cdn.openai.com/devhub/videos-learn/data-agent/v1/share-a-report.webm)


  

Chapter 5 of 5 in the [Data Agent training series](https://developers.openai.com/training/walkthroughs/data-analysis).


</figure>