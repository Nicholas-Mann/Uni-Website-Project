# ///////////////////////////////////////////////////////////////////////////
# @file: booking_test_cases.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
# ///////////////////////////////////////////////////////////////////////////

# Defining fixtures for different test cases
# The pytest.fixture decorator marks the function as a fixture
# The function is then called and its return value is passed to the test function as an argument


# Single booking test cases
# Fixture for single booking test case 1
@pytest.fixture
def booking_test_cases_single_1():
    booking_dict = {
        'booking_slot_ids': [170],
        'user_id': '1',
    }
    return booking_dict

# Fixture for single booking test case 2
@pytest.fixture
def booking_test_cases_single_2():
    booking_dict = {
        'booking_slot_ids': [177],
        'user_id': '1',
    }
    return booking_dict


# Fixture for single booking test case 3
@pytest.fixture
def booking_test_cases_single_3():
    booking_dict = {
        'booking_slot_ids': [180],
        'user_id': '2',
    }
    return booking_dict

# Fixture for single booking test case 4
@pytest.fixture
def booking_test_cases_single_4():
    booking_dict = {
        'booking_slot_ids': [173],
        'user_id': '2',
    }
    return booking_dict


# fixtures for multiple booking test cases
# Fixture for multiple booking test case 1
@pytest.fixture
def booking_test_cases_multi_1():
    booking_dict = {
        'user_id': 1,
        'booking_slot_ids': [170, 172, 173]
    }
    return booking_dict

# Fixture for multiple booking test case 2
@pytest.fixture
def booking_test_cases_multi_2():
    booking_dict = {
        'booking_slot_ids': [174, 175, 180],
        'user_id': '2',
    }
    return booking_dict