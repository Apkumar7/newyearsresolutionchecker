# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, datetime, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
def get_dates(checkins, resolution):
    days = set()
    for day, name in checkins:
        if name == resolution:
            days.add(date.fromisoformat(day))
    return days
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    return len(get_dates(checkins, resolution))


# -------- Level 2 --------
def count_streak(checkins, resolution, today, use_freeze):
    days = get_dates(checkins, resolution)
    if len(days) == 0:
        return (0,0)
    today = date.fromisoformat(today)
    day = min(days)
    longest = 0
    current = 0
    frozen_months = set()

    while day <= today:
        if day in days:
            current += 1
        elif day != today:
            month = (day.year, day.month)
            if use_freeze and month not in frozen_months:
                frozen_months.add(month)
            else:
                current = 0

        longest = max(longest, current)
        day += timedelta(days=1)

    return (longest, current)
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    return count_streak(checkins, resolution, today, False)


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    return count_streak(checkins, resolution, today, True)

# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def monday_of(day):
    return day - timedelta(days= day.weekday())
def weekly_streaks(checkins, resolution, per_week, today):
    days = get_dates(checkins, resolution)
    if len(days) == 0:
        return (0,0)
    this_week = monday_of(date.fromisoformat(today))
    week = monday_of(min(days))
    longest = 0
    current = 0

    while week <= this_week:
        count = 0
        for i in range(7):
            if week + timedelta(days = i) in days:
                count += 1

        if count >= per_week:
            current += 1
        elif week != this_week:
            current = 0
        longest = max(current, longest)
        week += timedelta(weeks = 1)
    return(longest, current)
def parse_date(text):
    for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    return None
def remove_last(checkins, resolution):
    for i in range(len(checkins) -1, -1, -1):
        if checkins[i][1] == resolution:
            checkins.pop(i)
            return True
        return False

# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    today = date.fromisoformat(today)
    checkins = []
    bad_lines = []

    for number, line in enumerate(lines, start=1):
        parts = line.lower().split(",")
        if len(parts) != 2:
            bad_lines.append(number)
            continue

        first = parts[0].strip()
        name = parts[1].strip()

        if name not in goals:
            bad_lines.append(number)
        elif first == "undo":
            if not remove_last(checkins, name):
                bad_lines.append(number)
        else:
            day = parse_date(first)
            if day is None or day > today:
                bad_lines.append(number)
            else:
                checkins.append((day.isoformat(), name))

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)
    rows = []

    for name, goal in goals.items():
        days = days_done(checkins, name)
        if goal == "daily":
            longest, current = freeze_streaks(checkins, name, today)
            unit = "days"
        else:
            longest, current = weekly_streaks(checkins, name, goal, today)
            unit = "weeks"
        rows.append((name, days, longest, current, unit))
    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows


if __name__ == "__main__":
    # Try your functions here.
     for name, days, longest, current, unit in report(RAW_LOG, GOALS, TODAY):
        print(f"{name}: {days} days done, longest streak {longest} {unit}, current {current} {unit}")
