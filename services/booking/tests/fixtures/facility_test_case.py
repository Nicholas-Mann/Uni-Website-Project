# ///////////////////////////////////////////////////////////////////////////
# @file: facility_test_case.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
# ///////////////////////////////////////////////////////////////////////////

# Defining fixtures for different test cases
# The pytest.fixture decorator marks the function as a fixture
# The function is then called and its return value is passed to the test function as an argument

# Fixture for facility test case 1
@pytest.fixture
def facility_test_cases_1():
    facility = {
        'name': 'Test Facility 1', # name of the facility.
        'capacity': '1', # the maximum capacity of the facility.
        'opening_time': '09:00:00', # the time when the facility opens.
        'closing_time': '17:00:00', # the time when the facility closes.
        'session_duration': '60', # the duration of each session in minutes.
        'slot_duration': '30', # the duration of each slot in minutes.
        'general_use': True, # specifies if the facility can be used by anyone.
        }
    return facility


# Fixture for facility test case 2
@pytest.fixture
def facility_test_cases_2():
    facility = {
        'name': 'Test Facility 2', # name of the facility.
        'capacity': '30', # the maximum capacity of the facility.
        'opening_time': '09:00:00', # the time when the facility opens.
        'closing_time': '17:00:00', # the time when the facility closes.
        'session_duration': '60', # the duration of each session in minutes.
        'slot_duration': '30', # the duration of each slot in minutes.
        'general_use': False, # specifies if the facility can be used by anyone.
    }
    return facility

