# Real Estate Brokerage & Property Management Platform

A standalone commercial and residential real estate software platform managing property listings, viewing appointments, escrow contract lifecycles, and broker commission fee calculations.

## Architecture
* `models.py`: Property listings, client profiles, viewing schedules, and transaction contracts.
* `exceptions.py`: Property availability, reserve price violations, and viewing collision exceptions.
* `services.py`: Real estate commission fee calculator and property transaction coordinator.
* `tests/`: Automated unit, collision, and parameterized test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest
