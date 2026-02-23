# Actividad 6.2 - Reservation System

## Run
python -m src.main

## Tests
python -m unittest discover -s tests -v

## Outputs
- Console output
- JSON files (created automatically):
  - hotels.json
  - customers.json
  - reservations.json

## Code Coverage
coverage run -m unittest discover -s tests
coverage report -m

## Static Analysis
### flake8
flake8 src tests

### pylint
pylint src
pylint tests

## Evidence
See /evidence folder for screenshots and output files.