# Beyond the Submission

Revisiting competition projects after the deadline: <https://v1has.github.io/beyond-the-submission/>

| Project | Article | Code and results |
|---|---|---|
| HackerRank Orchestrate, December 2026 | [A Marketing Agent in Retrospect](https://v1has.github.io/beyond-the-submission/a-marketing-agent-in-retrospect/) | [agentic-marketing-retrospective](https://github.com/v1has/agentic-marketing-retrospective) |

The website is in [site/](site). It needs no build step, and its pages also open directly from the folder.

- `site/index.html` lists the projects.
- `site/assets/` holds the design that all articles share.
- Each article has its own folder.

`python -B -X utf8 check.py` checks all links and every marked figure in the text. A push to `main` runs it and then publishes the site.

## Licence

[MIT](LICENSE)
