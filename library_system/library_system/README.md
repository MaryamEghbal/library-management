# Academic Library Catalog & Circulation Management System

A standalone software system for tracking book inventories, loan transactions across academic member tiers, renewals, and overdue fine assessments.

## Architecture
* `models.py`: Books, physical copies, academic members, and loan history records.
* `exceptions.py`: Circulation restrictions, overdue penalties, and renewal limit errors.
* `services.py`: Overdue fine calculation engine and loan circulation coordinator.
* `tests/`: Automated unit and lending invariant test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
