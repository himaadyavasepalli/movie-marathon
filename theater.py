# New Year's Eve Movie Marathon
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
# Find open group seats, choose the best spot, manage bookings, and plan across shows.
#

from data import CHART, EVENTS, SHOWS


# -------- Level 1 --------
# Every open seat, as a list of (row, seat).
#
# What it does: looks at every seat in the theater and collects the ones that
# are open ("O"), returning their positions as (row, seat) pairs.
# How: the chart is a list of rows, and each row is a sequence of seat marks.
# Two nested loops walk row by row, then seat by seat. enumerate(..., start=1)
# numbers rows and seats from 1 (like real theater seats) instead of from 0.
# Results come out in reading order: row 1 left to right, then row 2, and so on.
def open_seats(chart):
    seats = []  # collects the (row, seat) of each open seat
    for row_index, row in enumerate(chart, start=1):  # each row, numbered from 1
        for seat_index, seat in enumerate(row, start=1):  # each seat in that row, numbered from 1
            if seat == "O":  # "O" means the seat is open
                seats.append((row_index, seat_index))
    return seats

# -------- Level 2 --------
# Every way to seat `size` people side by side in one row.
# Each way is a list of (row, seat).
#
# What it does: finds every block of `size` open seats that sit next to each
# other in the same row. Blocks may overlap: in a row of 4 open seats, a group
# of 3 has 2 possible spots (seats 1-3 and seats 2-4).
# How: a "sliding window" of width `size` moves across each row one seat at a
# time. The last valid start is len(row) - size, so the window never runs past
# the end of the row. If every seat in the window is "O", the window's seats
# are turned into a list of (row, seat) pairs (seat numbers shifted by +1, since
# Python counts from 0 but seats count from 1) and added to the results.
def all_spots(chart, size):
    spots = [] #empty list
    if size <= 0:
        return spots #returns empty list for negatives or zero
    for row_index, row in enumerate(chart, start=1): #visits each row
        for start in range(len(row) - size + 1): #iterates through possible starting positions
            if all(seat == "O" for seat in row[start:start + size]): #checks if all seats in the range are open
                spot = []
                for seat_index in range(start, start + size):
                    spot.append((row_index, seat_index + 1))
                spots.append(spot)
    return spots


# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
#
# What it does: out of every spot from Level 2, keeps only the ones with space
# around them, then picks the one closest to the middle of the theater.
# How: two helpers below handle the space rule and the distance rule. Each spot
# gets a "score" (distance, -row, seat) and the smallest score wins:
#   - smaller distance wins first,
#   - on a tie, -row is smaller for a bigger row, so the row further from the
#     screen wins,
#   - on another tie, the smaller seat number (further left) wins.
# Python compares tuples one item at a time, which applies the rules in order.

# True if the group in `row_text` from seat `start` to seat `end` (numbered from
# 1) has an empty seat or a wall on both sides.
def has_space(row_text, start, end):
    left_ok = start == 1 or row_text[start - 2] == "O"  # seat start-1, as a 0-based index
    right_ok = end == len(row_text) or row_text[end] == "O"  # seat end+1, as a 0-based index
    return left_ok and right_ok


# How far a group is from the middle of the theater: rows from the middle row
# plus seats from the middle of its row. Middles can be halves, like 2.5.
def distance(chart, row, start, size):
    middle_row = (len(chart) + 1) / 2  # 5 rows -> 3, 4 rows -> 2.5
    middle_seat = (len(chart[row - 1]) + 1) / 2  # 9 seats -> 5, 4 seats -> 2.5
    group_middle = start + (size - 1) / 2  # seats 3 and 4 -> 3.5
    return abs(row - middle_row) + abs(group_middle - middle_seat)


def best_spot(chart, size):
    best = None  # leftmost (row, seat) of the best spot so far
    best_score = None
    for spot in all_spots(chart, size):  # reuse Level 2
        row, start = spot[0]  # leftmost seat of the group
        end = spot[-1][1]  # rightmost seat number of the group
        if not has_space(chart[row - 1], start, end):
            continue  # skip spots squeezed against a taken seat
        score = (distance(chart, row, start, size), -row, start)
        if best_score is None or score < best_score:
            best = (row, start)
            best_score = score
    return best


# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    return None


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    return None


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))
