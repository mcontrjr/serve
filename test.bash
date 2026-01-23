#!/usr/bin/env bash

API_TESTS="api"
WEB_UI_TESTS="web_ui"
HELP_MESSAGE="
Useage: test.bash [api|web_ui]
For help message: test.bash -h | --help
If no args are passed the test will run for both suites.
"

source .venv/bin/activate

if [ "$1" == "-h" ] || [ "$1" == "--help" ]; then
    echo "$HELP_MESSAGE"
    exit 0
elif [ "$1" == $API_TESTS ]; then
    echo "Running API tests..."
    pytest -m api --html=html_reports/api_report.html --self-contained-html
elif [ "$1" == $WEB_UI_TESTS ]; then
    echo "Running Web UI tests..."
    pytest -m web_ui --slowmo 500 -s --headed --tracing on --browser chromium --html=html_reports/web_ui_report.html --self-contained-html
else
    echo "Running all tests..."
    pytest --slowmo 500 -s --headed --tracing on --browser chromium --html=html_reports/report.html --self-contained-html
fi

