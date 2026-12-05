# Contributing

Open an issue describing the commercial problem, the learner's decision, and how they can verify the result. Keep scenarios reproducible. Use synthetic data and add the generation rule when you introduce a fixture.

A lab should have an owner persona, a measurable objective, a task, and a check with an expected result. Update the data dictionary when adding columns and document metric grain, time window and rounding when changing financial outputs. Use a separate training org for Salesforce changes and include positive and negative verification steps.

Before proposing a change, run `python -m revops build`, `python -m unittest discover -s tests -v`, and `python -m revops capstone`. Review generated fixture changes along with implementation changes.
