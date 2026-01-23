
# Serve Robotics Exercise

This README contains instructions on how to run the automation, overview of test cases covered and implementation details.

## Quickstart

Dependencies

- python >= 3.10
- pip
- venv python module

**[NOTE]** You need to add your credentials in .env first!
This project uses the `python-dotenv` module that imports your .env as enviroment variables in the project.
An example is provided in example.env that you can copy as your starting point.

```bash
# Sets up .venv and sources it
./setup.bash
# Runs full test suite (API + WEB_UI)
./test.bash
# For info on how to run
./test.bash -h
```

To only run either the api or web_ui suites you can pass a positional argument.

```bash
./test.bash api
# or
./test.bash web_ui
```

If you want to just run the tests with pytest directly:

```bash
source .venv/bin/activate
# full suite
pytest
# Using markers for each suite
pytest -m api
# or
pytest -m web_ui
```

## Overview

Both suites are implemented using pytest as the test execution framework and reporting.
Reports are generated in an html file under `html_reports` containing the suite that ran with some metrics.
Lets talk about this and some cool things you can do!

### API Suite

The endpoint I chose to write my test cases for was the POST Add Favorite (`https://api.themoviedb.org/3/account/{account_id}/favorite`).

In order to test it properly end-to-end I also used the GET endpoints for Favorite Movies (`https://api.themoviedb.org/3/account/{account_id}/favorite/movies`) and Favorite TV (`https://api.themoviedb.org/3/account/{account_id}/favorite/tv`).

The suite uses a client to interface with API under `api/client.py` and takes in an `Account` object.
The `Account` holds the token and account id which are needed for any call for this endpoint.
The `Account` class takes in these parameters or loads from the environment which is why your .env file should be configured.

The test case suite is 10 tests with a bonus one that is currently skipped to meet the requirement.
The fixtures for this suite is in `conftest.py` and are automatically imported into the test.
Each test case is a function in the `TestAddFavorite` class in the `test_api.py`.
Each test case has a docstring containing a couple of sentences of what it is testing and the assertions made.

### Web UI

The Web UI Automation is also implemented with pytest as well as playwright for it's speed and readability.
The structure of the project uses page object models that represent the pages for the UI.
The main pages (login, inventory, cart) are subclasses from a `BasePage` object.
This is the base class and provides all the basic lower level operations like accessing elements, clicking, and filling inputs.
**[NOTE]** based on inspecting the HTML for the [website](https://www.saucedemo.com/), I found that the `data-test` attribute was the most appropriate to use as the selector for page elements.

The main test is in `test_web_ui.py` and it's fixtures and configurations are defined in the `conftest.py` and automatically imported into the test.
The test uses the chromium browser and also has tracing as well which can be useful for debugging when a test case might have failed.
For more info on tracing and why this can be a cool addition check out [the docs](https://playwright.dev/python/docs/trace-viewer).
