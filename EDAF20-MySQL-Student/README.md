# EDAF20 Lab 3 — Movie booking with MySQL

**Who gets the last seat?** In Lab 2, D9–D10, you drew a sequence diagram in which Alice and Bob were both promised the last seat for *Whiplash* at Bio Söder. Find the point where a booking decision relied on outdated information. In Lab 3 you will prevent that outcome in `book_ticket`.

Connect **Kino** to the MariaDB database you populated on Puccini in Lab 2. Implement five read methods and one booking transaction, then test the two requests from your diagram.

**Both SQL files in the starter project are empty.** Bring your complete setup script from Lab 2 and write the verification queries yourself in Lab 3.

| File | Your task |
| --- | --- |
| `create_database.sql` | Replace the empty file with your Lab 2 script containing both the schema and the test data inserts. |
| `database.py` | Enter your local credentials and complete the six methods using your Lab 2 schema. |
| `verify_bookings.sql` | Write new read-only queries to check bookings and seat counts. |

The web server and interface in `app.py` and `static/`, the classes in `datamodel.py` and the Python connection code are provided. Run `database.py` to check your connection and list tables. Run `app.py` to open Kino. The Python application never runs either SQL file.

## 1. Reuse your Lab 2 database

### Copy your complete Lab 2 script

Extract the Lab 3 ZIP. Copy your saved Lab 2 `create_database.sql` into the folder containing `app.py`, replacing the empty file there. Check that the copy includes your table definitions, keys, constraints and all the statements that insert the Lab 2 test data. Keep your existing table and column names.

**Copy the file even if your tables already exist on the server.** Copying the file leaves your live database unchanged.

### Check the existing tables in DbVisualizer

1. Connect to `puccini.cs.lth.se` with your course account. The Python app uses MySQL Connector/Python to access the same MariaDB database. In SQL Commander, select the database named after your course username.
2. Run `SELECT DATABASE();` and `SHOW TABLES;` to check the selected database and visible tables.
3. If your Lab 2 tables and data are present, use them as they are. **Skip running `create_database.sql`.** Rerunning the script could delete existing bookings or insert duplicate data.
4. Run the setup script only when you deliberately need to restore the Lab 2 database. First confirm the selected database and review what the script will change. Check the Log tab for errors. If Auto Commit is off, commit the inserts after they succeed.

### Check the Lab 2 test data

Repeat the checks from Lab 2, D11. The starting data contains **3 users** (`alice`, `bob`, `carol`), **3 theaters**, **4 movies**, **7 performances** and **0 bookings**. All seats start free. The four tickets in your diagram were hypothetical. You will make those bookings through Kino in section 6. Include all seven screenings in the exercise, even when their dates are in the past.

| Movie | Date | Theater | Capacity |
| --- | --- | --- | ---: |
| Pulp Fiction | 2026-01-15 | Kino 1 | 120 |
| Pulp Fiction | 2026-02-01 | Kino 2 | 42 |
| Star Wars | 2026-02-14 | Bio Söder | 5 |
| The Big Lebowski | 2026-01-15 | Kino 2 | 42 |
| The Big Lebowski | 2026-01-20 | Bio Söder | 5 |
| Whiplash | 2026-02-01 | Kino 1 | 120 |
| Whiplash | 2026-02-02 | Bio Söder | 5 |

## 2. Open the project in VS Code

1. In VS Code, choose **File → Open Folder** and open the folder containing `app.py`.
2. Install Python 3 and the Microsoft Python extension for VS Code if needed. Python 3.11 or 3.12 is a good choice.
3. Open the Command Palette with **Cmd+Shift+P** on macOS or **Ctrl+Shift+P** on Windows. Choose **Python: Create Environment** → **Venv**. Select your Python interpreter and, if prompted, select `requirements.txt`.
4. If you already have a virtual environment, choose **Python: Select Interpreter** and select that environment.

If VS Code did not install the dependencies, open **Terminal → New Terminal** with the environment selected. Run the command for your platform.

| Platform | Command |
| --- | --- |
| macOS | `python3 -m pip install -r requirements.txt` |
| Windows | `python -m pip install -r requirements.txt` |

The only external package is `mysql-connector-python`.

## 3. Connect and run the starter app

Open `database.py` and locate these settings near the top.

```python
DB_HOST = "puccini.cs.lth.se"
DB_USER = ""
DB_PASSWORD = ""
```

Enter your course username and password between the empty quotes. These are the credentials you use in DbVisualizer. **Save the file** with **Cmd+S** on macOS or **Ctrl+S** on Windows.

1. With `database.py` open, choose **Run Python File in Terminal**. The terminal prints the file path, database name and visible tables. Kino needs at least one visible table to start. Check that your tables appear. This check works before you complete the six methods and does not validate your design or data.
2. Open **`app.py`** and choose **Run Python File in Terminal**. Your browser should open automatically. If it does not, open the local address printed in the terminal.
3. For the preview, enter **`alice`** and click **Sign in**. The other preview IDs are `bob` and `carol`. Once you implement `login`, Kino checks these IDs against your Lab 2 database. Keep your MySQL credentials out of the browser.

### What the starter app does

Before you implement the Python methods, the browser shows one example screening of *Whiplash* on 2026-02-02 at Bio Söder with five available seats. The starter methods return temporary values independently of the data in your Lab 2 database. The booking button displays a reminder and leaves the database unchanged.

**After editing Python code**, save the file, stop the running server with **Ctrl+C** in the terminal and run **`app.py`** again. Use the new browser address printed by the server. The **Refresh** button reloads data from the running app.

## 4. Implement the six methods

Find the numbered TODOs in `database.py`. Replace the temporary code with operations on your existing Lab 2 tables. Keep the method names, parameters and return types so the supplied interface continues to work.

| Order | Method | Required behaviour |
| --- | --- | --- |
| 1 | `login(user_id)` | Return `True` for any registered user and `False` for an unknown ID. |
| 2 | `get_movies()` | Return all movie titles as a list of strings in alphabetical order. |
| 3 | `get_dates(movie)` | Return the selected movie's dates as `YYYY-MM-DD` strings, earliest first. Return an empty list if there are no performances. |
| 4 | `get_show(movie, date)` | Return a `Show` with the title, date, theater and number of free seats. Return `None` if the performance does not exist. A sold-out show has zero free seats. |
| 5 | `get_reservations(user_id)` | Return a list of that user's `Reservation` objects in ascending booking-number order. Return an empty list if there are none. |
| 6 | `book_ticket(user_id, movie, date)` | Implement the last-seat transaction below. Return the new booking number on success or `None` if the performance is missing or full. |

### Working with MySQL

- Use the existing connection in `self.conn`. Close each cursor after use. The application opens and closes the connection for each request.
- Use `%s` placeholders for values. Pass the values separately to `cursor.execute()`. For one parameter, the tuple is written `(value,)`. Avoid string concatenation and f-strings when inserting values into SQL.
- MySQL can return a Python date object. The browser expects date strings in the same format as the sample data.

### TODO 6. Implement the transaction from your Lab 2 diagram

In `database.py`, replace the temporary exception in `book_ticket(user_id, movie, date)`. Your code must work for every user and performance. Each request gets a separate connection. Both customers may have seen one available seat before either request arrives.

1. **Start a transaction.** The connection uses `autocommit=True`. Explicitly start a transaction on `self.conn` and use that connection for the entire booking.
2. **Protect the last seat.** Decide whether a seat is available inside the transaction. Choose a database mechanism that prevents another connection from claiming the same remaining seat. Consider what happens if both requests check availability before either has updated the count. The browser's earlier availability check cannot reserve a seat.
3. **Finish every path.** Handle each outcome below. The caller manages the connection.

| Outcome | Database changes | Method result |
| --- | --- | --- |
| A seat is available | Record one booking and increase the booked-seat count for that performance by one. Commit both changes together. | Return the database-generated booking number after the commit succeeds. |
| The performance is missing or full | End the transaction without changing any data. | Return `None`. |
| A database operation fails | Roll back the entire booking, including any earlier change to the seat count. | Propagate the error. |

The two changes must succeed or fail together. You must also prevent two requests from both succeeding when only one seat remains. Be ready to explain how your implementation satisfies both requirements.

## 5. Write your own verification queries

Open the empty `verify_bookings.sql` in DbVisualizer. Write your own read-only queries from scratch using your Lab 2 schema. For **every** screening, including those with no bookings, use your results to answer these questions.

- What are the movie, date, theater, capacity and stored number of booked seats?
- How many tickets have actually been recorded? Count them independently from the booking records.
- Do the two counts agree? Are both between zero and the theater capacity?

Save your queries. Run them in SQL Commander before booking and after each test below. Compare by movie and date. A screening with no booking records must count as zero. Check that your queries would reveal a mismatch or an overbooked screening.

## 6. Recreate the situation from Lab 2

Run your verification script in DbVisualizer before you start and after each stage. The expected values assume the starting state from D11. If you have already made bookings, inspect them before continuing. Each successful attempt stores a real ticket.

### Set up the last seat in Kino

1. **Sign in.** Confirm that Kino rejects an unknown ID. Sign in as `alice`. Check that all four movies appear in alphabetical order.
2. **Check both dates.** Select *Whiplash*. Expect 120 free seats at Kino 1 on 2026-02-01 and five at Bio Söder on 2026-02-02. Make all bookings for **2026-02-02**.
3. **Alice books once.** Click **Book one ticket** once. Check that four seats remain and record the booking number under **My reservations**. Restart the app, sign in again as `alice` and check that the ticket persists.
4. **Bob books three times.** Open the same local address in a private browser window. Sign in as `bob` and select the same performance. Bob should see four free seats and no reservations. Book three tickets, one at a time. Check that Alice sees only her ticket and Bob sees three distinct booking numbers.

### Compete for the last seat

Select *Whiplash* on 2026-02-02 in both windows and click **Refresh** in each. Check in DbVisualizer that the stored count and the number of tickets are both four. **Choose one of the following tests.** A successful test uses the last available seat.

**Option A. Use two browser windows**

While both windows show one free seat, click **Book one ticket** in each as close together as possible. Do not refresh between clicks. Exactly one person should get a new booking number. The other should see that the performance is sold out.

**Option B. Start both requests from Python**

For a coordinated test, copy the following code into a temporary file named `test_last_seat.py` next to `database.py`. Use **Run Python File in Terminal** with the same interpreter as Kino. Leave the browser booking buttons alone during this test.

Each worker opens its own connection and reads the available seats. The barrier waits until both workers have seen one free seat, then releases them to call your method. This uses your real course database.

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from database import Database

movie, date = "Whiplash", "2026-02-02"
ready = Barrier(2, timeout=15)


def attempt(user):
    db = Database()
    try:
        if not db.open_connection():
            raise RuntimeError(f"{user} could not connect")
        show = db.get_show(movie, date)
        if show is None or show.free_seats != 1:
            raise RuntimeError("The test requires exactly one free seat")
        ready.wait()
        return db.book_ticket(user, movie, date)
    except Exception:
        ready.abort()
        raise
    finally:
        db.close_connection()


with ThreadPoolExecutor(max_workers=2) as pool:
    users = ("alice", "bob")
    results = dict(zip(users, pool.map(attempt, users)))

print(results)
numbers = [value for value in results.values() if type(value) is int]
if len(numbers) != 1 or None not in results.values():
    raise AssertionError("Expected one booking number and one None")
```

Either customer may get the booking number. An exception is a failed test. If the test stops, check the current counts and reservations before trying again.

### Verify the outcome

Refresh both windows. Both should show **Sold out**. Only the winner should have one new reservation. The winning call returns the generated booking number and the other returns `None`. Verify that the new number belongs to the winner. The performance at Kino 1 on 2026-02-01 must still have 120 free seats.

Compare your SQL results and the free seats shown in Kino for *Whiplash* at Bio Söder on 2026-02-02.

| Stage | Stored count | Tickets counted | Free seats |
| --- | ---: | ---: | ---: |
| Before booking | 0 | 0 | 5 |
| After Alice's first ticket | 1 | 1 | 4 |
| After Bob's three tickets | 4 | 4 | 1 |
| After both final attempts | 5 | 5 | 0 |

### Return to your diagram from D9–D10

Mark where each transaction begins and ends. Identify the operation that prevents the second booking and show the response each customer receives. Even when both users see one seat, the database may execute the requests one after the other. Explain why your implementation also works when the requests overlap. A single successful run cannot establish that on its own.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The terminal reports missing credentials after you entered them | Save `database.py` and check that its path matches the one printed in the terminal. |
| The terminal lists tables but no browser opens | Run `app.py`. Running `database.py` checks the connection and exits. |
| Python cannot import the MySQL driver | Select the correct interpreter in VS Code, open a new terminal and install `requirements.txt` in that environment. |
| Access denied or unknown database | Verify your MySQL username and password. Your username must match your assigned database name. |
| A table is missing or empty | Check the selected database, the Lab 2 table names and any uncommitted inserts. Restore only what is missing. |
| The browser still shows the preview | Check which TODOs still return temporary values. Save and restart the Python server after editing. |

**Before sharing or submitting your work, clear `DB_USER` and `DB_PASSWORD` in the copy you share.**
