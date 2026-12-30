# Hi, I'm Max 👋

*Testing with punk rock energy.*

**I'm an SDET with 13 years in QA. Now I build AI agents that find the bug, write the test, and deliver the fix.**

My LinkedIn says *AI Automation of AI Agents*. Yes, it's as recursive as it sounds.

## It started at my day job

A developer moves a ticket to QA. That's where my automation kicks in.

I verify that what's been built matches what's been requested and that the tests cover both. I've automated much of that workflow with **AI agents, Playwright, and CI**. Some agents I built myself, others together with the team.

| What I do | What I've automated |
| :--- | :--- |
| **Verify the ticket** | Validate the implementation against requirements and acceptance criteria in the PR environment. |
| **Find the gaps** | Identify gaps in requirements, implementation, and test coverage across tickets and epics. |
| **Write tests. Test them.** | UI end-to-end (Playwright), frontend unit and component (QUnit, Ember), backend and API (Mocha, Vitest), and contract tests. Mutation testing (Stryker) to keep them honest. |
| **Review the PR** | Code and QA reviews, targeted test execution, and feedback. |
| **Keep CI healthy** | Nightly failure triage, live reproduction, flaky test investigation, and test healing. |
| **Chase the bugs** | Jira reporting, root cause analysis, and occasional bug fixes. |

## Then I took it open source

What started as a collection of specialized agents at work became a personal experiment. Could I build **one QA agent that works across different projects** while helping the open-source community?

And why stop at "found a bug"?

**Find → Reproduce → Debug → Fix → Prove → Own it**

**Prove** is my favorite part. Remove the fix. Run the test. If it stays green, it was decoration.

**Own it** is my part. The agents are fast, but the name on the pull request is mine.

## Helping

Volunteers write great software and rarely have a QA team. Now they can borrow mine, and it comes with fixes.

<p align="center">
  <a href="https://github.com/search?q=author%3AMaksymKuzenko%20is%3Apr%20-user%3AMaksymKuzenko&type=pullrequests"><img src="assets/board.svg" alt="Found and posted: 6 bugs, 5 test gaps. Fixed or covered: 8 bugs, 4 test gaps. Merged: 2 bugs, 1 test gap." width="830"></a>
</p>

<p align="center"><sub>Every fix comes with automated tests. Some of the bugs were reported by others.</sub></p>

Some of my favorites:

- [Mocked files that broke as soon as they met an enum](https://github.com/storybookjs/storybook/pull/38505)
- [Inline code that fell apart over several lines](https://github.com/storybookjs/storybook/pull/38506)
- [Tests for the parser that reads your grandma's recipe](https://github.com/mealie-recipes/mealie/pull/9582)

<p align="center"><b>Open-source projects I help</b></p>

<p align="center">
  <a href="https://github.com/storybookjs/storybook/pulls?q=is%3Apr+author%3AMaksymKuzenko"><img src="https://github.com/storybookjs.png?size=96" alt="Storybook" title="Storybook" width="56"></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/mealie-recipes/mealie/pulls?q=is%3Apr+author%3AMaksymKuzenko"><img src="https://github.com/mealie-recipes.png?size=96" alt="Mealie" title="Mealie" width="56"></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/kestra-io/kestra/issues?q=author%3AMaksymKuzenko"><img src="https://github.com/kestra-io.png?size=96" alt="Kestra" title="Kestra" width="56"></a>
</p>

## Apparently, I'm writing a book

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/qa-is-not-dead-dark.png">
    <img src="assets/qa-is-not-dead-light.png" alt="QA Is Not Dead! Testing in the AI era" width="320">
  </picture>
</p>

> QA engineers have trust issues.

That's how chapter one opens. Ten chapters on testing AI, living with answers that change every time, and finding out whether an agent really did what it says it did.

**Status:** in progress. QA is still alive. So is the author.

## Experience

<table>
  <tr><td>2024 – now</td><td><b>Optro</b></td><td>Software Engineer in Test, now with agents</td></tr>
  <tr><td>2021 – 2024</td><td><b>Unanet</b></td><td>Senior SDET</td></tr>
  <tr><td>2016 – 2021</td><td><b>Provectus</b></td><td>From QA engineer to senior, with tech lead duties</td></tr>
  <tr><td>2013 – 2016</td><td><b>HYS Enterprise, RingCentral</b></td><td>Phones, mobile operators, and a lot of regression</td></tr>
</table>

**Languages:** TypeScript, JavaScript, Python, Java<br>
**Testing:** Playwright, Cypress, Selenium, QUnit, Vitest, Mocha, pytest, Stryker, API and contract testing, Jenkins<br>
**AI:** agents, evals, Claude API, Claude Code

## Need help with testing, a flaky suite, or your first QA agent?

[Message me on LinkedIn](https://www.linkedin.com/in/maksymkuzenko). If you run an open-source project and nobody has time for the tests, that's exactly the message I'd like to get.

*Question authority. Especially if it returns 200 OK.*
