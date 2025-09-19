# movie_booking.py - Simple console Movie Ticket Booking System
# Works in IDLE (Python 3). Copy this into a file and run.
import uuid
import datetime

MOVIES = {
    1: {
        "title": "The Amazing Python",
        "duration_min": 125,
        "rating": "U/A",
        "shows": {
            "10:00": {"price": 150, "rows": 5, "cols": 6},
            "14:30": {"price": 180, "rows": 5, "cols": 6},
            "19:00": {"price": 220, "rows": 6, "cols": 8},
        },
    },
    2: {
        "title": "Data Science Detective",
        "duration_min": 110,
        "rating": "U/A",
        "shows": {
            "11:15": {"price": 140, "rows": 5, "cols": 6},
            "16:00": {"price": 200, "rows": 6, "cols": 8},
            "20:30": {"price": 240, "rows": 6, "cols": 8},
        },
    },
    3: {
        "title": "AI & The Future",
        "duration_min": 135,
        "rating": "A",
        "shows": {
            "09:00": {"price": 130, "rows": 4, "cols": 5},
            "13:45": {"price": 170, "rows": 5, "cols": 6},
            "18:15": {"price": 210, "rows": 6, "cols": 8},
        },
    },
}

# In-memory seat availability: key = (movie_id, show_time)
SEAT_MAPS = {}

def init_seat_map(movie_id, show_time):
    key = (movie_id, show_time)
    if key in SEAT_MAPS:
        return SEAT_MAPS[key]
    show_info = MOVIES[movie_id]["shows"][show_time]
    rows, cols = show_info["rows"], show_info["cols"]
    seat_map = [[False for _ in range(cols)] for __ in range(rows)]
    SEAT_MAPS[key] = seat_map
    return seat_map

def display_movies():
    print("Available movies today:")
    for mid, m in MOVIES.items():
        print(f"{mid}. {m['title']} ({m['duration_min']} min, Rating: {m['rating']})")
        times = ', '.join(m['shows'].keys())
        print(f"   Show times: {times}")
    print()

def display_seats(movie_id, show_time):
    seat_map = init_seat_map(movie_id, show_time)
    rows, cols = len(seat_map), len(seat_map[0])
    print(f"\nSeating for '{MOVIES[movie_id]['title']}' at {show_time}:")
    header = "    " + " ".join(f"{c+1:>2}" for c in range(cols))
    print(header)
    for r in range(rows):
        row_str = f"R{r+1:>2} " + " ".join(" X" if seat_map[r][c] else " O" for c in range(cols))
        print(row_str)
    print("O = available, X = booked\n")

def select_seat(movie_id, show_time, r, c):
    seat_map = init_seat_map(movie_id, show_time)
    rows, cols = len(seat_map), len(seat_map[0])
    if not (1 <= r <= rows and 1 <= c <= cols):
        raise ValueError("Seat coordinates out of range.")
    if seat_map[r-1][c-1]:
        return False
    seat_map[r-1][c-1] = True
    return True

def calculate_total(movie_id, show_time, qty):
    price = MOVIES[movie_id]["shows"][show_time]["price"]
    return price * qty

def generate_ticket(customer_name, movie_id, show_time, seats, total):
    ticket_id = str(uuid.uuid4())[:8].upper()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ticket = {
        "ticket_id": ticket_id,
        "generated_at": now,
        "customer_name": customer_name,
        "movie": MOVIES[movie_id]["title"],
        "show_time": show_time,
        "seats": seats,
        "total": total,
    }
    return ticket

def save_ticket(ticket):
    fname = f"ticket_{ticket['ticket_id']}.txt"
    with open(fname, "w") as f:
        f.write("----- Movie Ticket -----\n")
        for k, v in ticket.items():
            f.write(f"{k}: {v}\n")
    return fname

def run_interactive():
    print("Welcome to Simple Movie Ticket Booking (console version)")
    while True:
        display_movies()
        try:
            mid = int(input("Enter movie number to book (0 to quit): ").strip())
        except ValueError:
            print("Please enter a number.\n")
            continue
        if mid == 0:
            print("Goodbye!")
            break
        if mid not in MOVIES:
            print("Invalid movie selection.\n")
            continue
        movie = MOVIES[mid]
        print(f"Selected: {movie['title']}")
        show_time = input(f"Enter show time from available ({', '.join(movie['shows'].keys())}): ").strip()
        if show_time not in movie['shows']:
            print("Invalid show time.\n")
            continue
        display_seats(mid, show_time)
        try:
            qty = int(input("How many tickets would you like to book? ").strip())
        except ValueError:
            print("Enter a valid number.\n")
            continue
        seats = []
        for i in range(qty):
            while True:
                coord = input(f"Enter seat {i+1} as row,col (example 1,2): ").strip()
                try:
                    r_str, c_str = coord.split(",")
                    r, c = int(r_str), int(c_str)
                    ok = select_seat(mid, show_time, r, c)
                    if not ok:
                        print("Seat is already booked. Choose a different seat.")
                        continue
                    seats.append(f"R{r}C{c}")
                    break
                except Exception as e:
                    print("Invalid seat or input. Try again.", e)
        total = calculate_total(mid, show_time, qty)
        name = input("Enter your name for the booking: ").strip() or "Guest"
        ticket = generate_ticket(name, mid, show_time, seats, total)
        fname = save_ticket(ticket)
        print("\nBooking confirmed! Here is your ticket summary:\n")
        for k, v in ticket.items():
            print(f"{k}: {v}")
        print(f"Ticket saved to: {fname}\n")
        cont = input("Do you want to make another booking? (y/n): ").strip().lower()
        if cont != "y":
            print("Thank you for using the booking system. Enjoy the movie!")
            break

if __name__ == "__main__":
    run_interactive()
