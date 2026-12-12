"""Icelandic Yule window-shoe season, in device-local WALL_DAY values.

Visit Iceland describes leaving a shoe in the window from 11 to 24 December:
https://www.visiticeland.com/article/christmas-in-iceland/
The year-round clockwork show remains unchanged when this decoration is absent.
"""
from datetime import date, timedelta

EPOCH = date(2000, 1, 1)


def shoes_visible(day, enabled=True):
    day = EPOCH + timedelta(days=int(day))
    return bool(enabled and day.month == 12 and 11 <= day.day <= 24)
