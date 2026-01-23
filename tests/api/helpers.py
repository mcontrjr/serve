"""
This is for helper methods to use for testing and readability in test_api.py
"""
from enum import IntEnum

class RespCodes(IntEnum):
    """ Class to store resp codes used to avoid magic numbers """
    OK = 200
    REDIRECTION = 300
    UNAUTHORIZED = 401
    NOT_FOUND = 404

def successful_resp_code(status_code: int) -> bool:
    """ Returns whether a status_code is in the succssful range """
    return status_code >= RespCodes.OK and status_code < RespCodes.REDIRECTION


