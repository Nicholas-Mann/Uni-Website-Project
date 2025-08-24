# ///////////////////////////////////////////////////////////////////////////
# @file: event_test_cases.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# Importing the pytest module
import pytest
# ///////////////////////////////////////////////////////////////////////////

# Defining fixtures for different test cases
# The pytest.fixture decorator marks the function as a fixture
# The function is then called and its return value is passed to the test function as an argument


# Fixture for event test case 1
@pytest.fixture
def event_test_cases_1():
    event = {
        'name': 'Test Event 1',          # Event name
        'capacity': '1',                # Event capacity
        'start_time': '09:00:00',       # Start time of the event
        'end_time': '12:00:00',         # End time of the event
        'day': 'Monday',                # Day of the event
        'slot_duration': '30',          # Duration of each time slot within the event
        'facility_id': '1',             # Facility ID associated with the event
        'bookable': True,               # If the event is bookable
    }
    return event

# Fixture for event test case 2
@pytest.fixture
def event_test_cases_2():
    event = {
        'name': 'Test Event 2',          # Event name
        'capacity': '1',                # Event capacity
        'start_time': '09:00:00',       # Start time of the event
        'end_time': '12:00:00',         # End time of the event
        'day': 'Tuesday',               # Day of the event
        'slot_duration': '30',          # Duration of each time slot within the event
        'facility_id': '4',             # Facility ID associated with the event
        'bookable': True,               # If the event is bookable
    }
    return event
