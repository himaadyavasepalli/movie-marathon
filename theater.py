# New Year's Eve Movie Marathon
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
# Find open group seats, choose the best spot, manage bookings, and plan across shows.
#

from data import CHART, EVENTS, SHOWS


# -------- Level 1 -------- 
# Title: Open seats
# Every open seat, as a list of (row, seat).
#
# What it does: looks at every seat in the theater and collects the ones that
# are open ("O"), returning their positions as (row, seat) pairs.
# chart = list of rows 
# each row = a sequence of seats
# Two nested loops walk row by row, then seat by seat
# numbers rows and seats from 1 (like real theater seats) instead of from 0.
def open_seats(chart):
    seats = []  # collects the (row, seat) of each open seat
    for row_index, row in enumerate(chart, start=1):  # each row, numbered from 1
        for seat_index, seat in enumerate(row, start=1):  # each seat in that row, numbered from 1
            if seat == "O":  # "O" means the seat is open
                seats.append((row_index, seat_index))
    return seats

# -------- Level 2 -------- 
# Title: Seats together
# Every way to seat `size` people side by side in one row.
# Each way is a list of (row, seat).
# What it does: finds every block of `size` open seats that sit next to each other in the same row.
# Blocks may overlap
# How: a "sliding window" of width `size` moves across each row one seat at a time. 
# The last valid start is len(row) - size, so the window never runs past the end of the row.
# If every seat in the window is "O", the window's seats
# are turned into a list of (row, seat) pairs (seat numbers shifted by +1, since
# Python counts from 0 but seats count from 1) and added to the results.
def all_spots(chart, size):
    spots = [] #empty list
    if size <= 0:
        return spots #returns empty list for negatives or zero
    for row_index, row in enumerate(chart, start=1): #visits each row #this start is different than the next few lines
        for start in range(len(row) - size + 1): #iterates through possible starting positions
            if all(seat == "O" for seat in row[start:start + size]): #checks if all seats in the range are open
                spot = []  
                for seat_index in range(start, start + size):
                    spot.append((row_index, seat_index + 1)) #collects first open spot and adds it to the end of the list
                spots.append(spot)
    return spots


# -------- Level 3 --------
# Title: Best spot
# The (row, seat) of the leftmost seat of the best spot, or None.
# What it does: out of every spot from Level 2, keeps the ones with space around them 
# then closest to the middle of the theater.
# How: two helpers below handle the space rule and the distance rule. 
# Each spot gets a "score" (distance, -row, seat) and the smallest score wins:
#   - smaller distance wins first,
#   - on a tie, -row is smaller for a bigger row, so the row further from the screen wins,
#   - another tie = smaller seat number (further left) wins.
def has_space(row_text, start, end): #row_text is the seats in this row
    left_ok = start == 1 or row_text[start - 2] == "O"  # seat start-1, as a 0-based index 
    # the above checks if the group is near a wall or has an empty seat next to it on the left side.
    right_ok = end == len(row_text) or row_text[end] == "O"  # seat end+1, as a 0-based index
    # the group ends on the right side or the seat next to them is open 
    return left_ok and right_ok


# How far a group is from the middle of the theater
def distance(chart, row, start, size):
    middle_row = (len(chart) + 1) / 2  # 5 rows -> 3
    middle_seat = (len(chart[row - 1]) + 1) / 2  # 9 seats -> 5
    group_middle = start + (size - 1) / 2  # seats 3 and 4 -> 3.5
    # the formula is last+first(which is 1)/2 which finds us the average
    return abs(row - middle_row) + abs(group_middle - middle_seat)


def best_spot(chart, size):
    best = None  # leftmost (row, seat) of the best spot so far
    best_score = None
    for spot in all_spots(chart, size):  # goes thru every spot that fits (throwback to level 2)
        row, start = spot[0]  # leftmost seat of the group
        end = spot[-1][1]  # rightmost seat number of the group
        if not has_space(chart[row - 1], start, end):
            continue  # skip spots squeezed against a taken seat
        score = (distance(chart, row, start, size), -row, start)
        if best_score is None or score < best_score: #if this spot is better than the current best, update best and best_score
            best = (row, start)
            best_score = score
    return best


# -------- Level 4 --------
# Title: Run the night
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist)
# What it does: seating groups, freeing seats on cancellations and giving freed seats to the waitlist.
# How: the chart is copied into a list of lists, one list of seat marks per row, because Python strings can't be changed in place. 
# Lists can, so seats can be switched between "O" and "X". The original chart is never touched.
# Three things are tracked:
#   seated   - name -> (row, seat) of the leftmost seat of their spot
#   sizes    - name -> group size, needed to free seats or seat waitlisters later
#   waitlist - names waiting, in the order they asked
# At the end the rows are joined back into strings.

# Mark `size` seats in a row as `mark` ("X" to book them, "O" to free them),
# starting from the leftmost seat (row, seat).
def set_seats(seats, row, seat, size, mark):
    for s in range(seat, seat + size):
        seats[row - 1][s - 1] = mark  # numbers start at 1, list indexes at 0


# Give the group its best spot if there is one. Returns True if they got seats.
def try_to_seat(seats, seated, name, size):
    spot = best_spot(seats, size)  # reuse Level 3; it works on lists too
    if spot is None:
        return False
    row, seat = spot
    set_seats(seats, row, seat, size, "X")
    seated[name] = spot
    return True


def run_night(chart, events):
    seats = [list(row) for row in chart]  # a copy we're allowed to change
    seated = {}
    sizes = {}
    waitlist = []

    for event in events:
        if event[0] == "book":
            _, name, size = event
            sizes[name] = size
            if not try_to_seat(seats, seated, name, size):
                waitlist.append(name)  # no room: wait at the end of the line

        elif event[0] == "cancel":
            name = event[1]
            if name in waitlist:
                waitlist.remove(name)  # never had seats, so nothing opens up
            elif name in seated:
                row, seat = seated.pop(name)
                set_seats(seats, row, seat, sizes[name], "O")
                # Seats opened: go through the waitlist once, in order.
                # Loop over a copy so removing names doesn't skip anyone.
                for waiting in list(waitlist):
                    if try_to_seat(seats, seated, waiting, sizes[waiting]):
                        waitlist.remove(waiting)

    final_chart = ["".join(row) for row in seats]  # back to strings
    return final_chart, seated, waitlist


# -------- Level 5 --------
# Title: The whole marathon
# One spot per show for a group that stays all night, with the fewest moves.
#
# What it does: picks a spot for the group at every show so they move as few
# times as possible, using total distance from the middle to break ties.
# Why not just take the best spot at each show? The best spot now might force a move later. 
# With SHOWS and a group of 2 that greedy idea moves 3 times, but the right plan moves only once.
# How: go show by show and, for every spot the group could sit in at that show, remember the cheapest way to end up there.
# The cost of a plan is the pair(moves, total distance), 
# compared like Level 3's score: fewer moves first,then smaller distance.
#   - At the first show, each spot costs (0 moves, its distance).
#   - At each later show, a spot's cost is the cheapest previous spot's cost,
#     plus 1 move if the spot changed, plus this spot's distance.
#   - Each spot also remembers which previous spot it came from, so at the end
#     we can start from the cheapest final spot and walk back to show 1.
# Keeping only the cheapest way into each spot is safe because what happens
# later depends only on where the group sits now, not how they got there.

# Every spot at this show that follows the space rule, as a dictionary of
# leftmost (row, seat) -> distance from the middle.
def spaced_spots(chart, size):
    spots = {}
    for spot in all_spots(chart, size):  # reuse Level 2
        row, start = spot[0]
        end = spot[-1][1]
        if has_space(chart[row - 1], start, end):  # reuse Level 3
            spots[(row, start)] = distance(chart, row, start, size)
    return spots


def marathon_plan(shows, size):
    if not shows:
        return []

    # For the current show: spot -> (moves, total distance) of the cheapest
    # plan that ends in that spot.
    cost = {}
    # came_from[i][spot] is the spot used at show i-1 in that cheapest plan.
    came_from = []

    for i, (_, chart) in enumerate(shows):  # the show time isn't needed
        spots = spaced_spots(chart, size)
        if not spots:
            return None  # this show has no spot for the group at all

        new_cost = {}
        links = {}
        for spot, dist in spots.items():
            if i == 0:
                new_cost[spot] = (0, dist)  # first show: no moves yet
                links[spot] = None
                continue
            # Try arriving from every spot used at the previous show.
            for prev, (moves, total) in cost.items():
                moved = 0 if prev == spot else 1
                option = (moves + moved, total + dist)
                if spot not in new_cost or option < new_cost[spot]:
                    new_cost[spot] = option
                    links[spot] = prev
        cost = new_cost
        came_from.append(links)

    # Start from the cheapest spot at the last show and follow the links back.
    spot = min(cost, key=lambda s: cost[s])
    plan = []
    for i in range(len(shows) - 1, -1, -1):
        plan.append(spot)
        spot = came_from[i][spot]
    plan.reverse()  # we built it last show first
    return plan


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))          # Level 1
    print(all_spots(CHART, 2))        # Level 2
    print(best_spot(CHART, 2))        # Level 3
    print(run_night(CHART, EVENTS))   # Level 4
    print(marathon_plan(SHOWS, 2))    # Level 5
