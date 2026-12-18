---
icon: lucide/heart-handshake
---
# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit helps, and credit will always be given.

You can contribute in many ways.

## Types of contributions

### Reporting bugs

Report bugs at https://github.com/osprey-oss/deptry/issues.

If you are reporting a bug, please include:

* Your operating system name and version.
* Any details about your local setup that might be helpful in troubleshooting.
* Detailed steps to reproduce the bug.

### Fixing bugs

Look through the GitHub issues for bugs. Anything tagged with `bug` and `help wanted` is open to whoever wants to implement a fix for it.

### Implementing features

Look through the GitHub issues for features. Anything tagged with `enhancement` and `help wanted` is open to whoever wants to implement it.

### Writing documentation

_deptry_ could always use more documentation, whether as part of the official documentation, in docstrings, or even on the web in blog posts, articles, and such.

### Submitting feedback

The best way to send feedback is to file an issue at https://github.com/osprey-oss/deptry/issues.

If you are proposing a new feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.
* Remember that this is a volunteer-driven project, and that contributions are welcome :)

## Get started!

Ready to contribute? Here's how to set up _deptry_ for local development. Please note this documentation assumes you
already have [uv](https://docs.astral.sh/uv/), [Git](https://git-scm.com/) and [pre-commit](https://pre-commit.com/)
installed and ready to go.

1. [Fork](https://github.com/osprey-oss/deptry/fork) the _deptry_ repository on GitHub.

2. Clone your fork locally:
    ```bash
    cd <directory_in_which_repo_should_be_created>
    git clone git@github.com:YOUR_NAME/deptry.git
    ```

3. Now you need to set up your local environment. Navigate into the directory:
    ```bash
    cd deptry
    ```

    Then, install the virtual environment with:
    ```bash
    uv sync
    ```

4. Install `pre-commit` hooks to run linters/formatters at commit time:
    ```bash
    pre-commit install
    ```

5. Create a branch for local development:
    ```bash
    git checkout -b name-of-your-bugfix-or-feature
    ```

    Now you can make your changes locally.

6. If you are adding a feature or fixing a bug, make sure to add tests in the `tests` directory.

7. Once you're done, validate that all unit and functional tests are passing:
    ```bash
    just test
    ```

    Note: running this command requires you to have just installed, see [here](https://just.systems/man/en/installation.html).

8. Before submitting a pull request, you should also run [tox](https://tox.wiki/en/latest/). This will run the tests across all the Python versions that _deptry_ supports:
    ```bash
    tox
    ```

    This requires you to have multiple versions of Python installed.
    This step is also triggered in the CI pipeline, so you could also choose to skip this step locally.

9. Commit your changes and push your branch to GitHub:
    ```bash
    git add .
    git commit -m "Your detailed description of your changes."
    git push origin name-of-your-bugfix-or-feature
    ```

10. Submit a pull request through GitHub.

## Pull request guidelines

Before you submit a pull request, ensure that it meets the following guidelines:

1. If the pull request adds a functionality or fixes a bug, the pull request should include tests.
2. If the pull request adds a functionality, the documentation in `docs` directory should probably be updated.

## AI-assisted contributions

We welcome contributions made with the help of AI tools such as coding assistants and agents, under the following
conditions:

1. **You are responsible for your contribution.** You must review, understand and be able to explain every change in
   your pull request, and respond to review comments yourself. "The AI wrote it" is not an answer to a review question.
2. **Disclose AI usage.** If AI tools generated a meaningful part of your code, tests or documentation, mention it in
   the pull request description, including which tool you used.
3. **No autonomous agents.** Pull requests, issues and comments must be submitted by a human. We do not accept
   contributions opened by fully autonomous agents.
4. **Keep it focused.** Large, unsolicited or low-effort generated pull requests and issues may be closed without
   review. If you plan a substantial change, open an issue first to discuss it.
5. **Quality bar is unchanged.** AI-assisted contributions must meet the same standards as any other contribution:
   tests, documentation, passing CI and a clear description.

The repository contains an [`AGENTS.md`](https://github.com/osprey-oss/deptry/blob/main/AGENTS.md) file with
project-specific instructions for coding agents. Most agents pick it up automatically.
