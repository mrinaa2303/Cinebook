from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import mysql.connector
from mysql.connector import Error
import hashlib
import os
import json
from datetime import datetime, timedelta,date
from functools import wraps

app = Flask(__name__)
app.secret_key = 'cinebook_secret_key_2024'

# ─── DB CONFIG ────────────────────────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': ':199zP37',        # ← change to your MySQL password
    'database': 'cinebook',
    'charset': 'utf8mb4'
}

def get_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"DB Error: {e}")
        return None

def query(sql, params=None, fetchone=False, fetchall=False, commit=False):
    conn = get_db()
    if not conn:
        return None
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        if commit:
            conn.commit()
            return cur.lastrowid
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
    except Error as e:
        print(f"Query error: {e}")
        return None
    finally:
        conn.close()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def fix_time(val):
    """Convert timedelta (from MySQL TIME column) to a real datetime.time object."""
    if val is None:
        return None
    if isinstance(val, timedelta):
        total_seconds = int(val.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        from datetime import time as dt_time
        return dt_time(hours % 24, minutes, seconds)
    return val

def fix_show_times(rows):
    """Fix show_time field on a list of row dicts."""
    if not rows:
        return rows
    for row in rows:
        if 'show_time' in row:
            row['show_time'] = fix_time(row['show_time'])
    return rows

def fix_show_time(row):
    """Fix show_time on a single row dict."""
    if row and 'show_time' in row:
        row['show_time'] = fix_time(row['show_time'])
    return row


# ─── AUTH DECORATOR ───────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('movies'))
        return f(*args, **kwargs)
    return decorated

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('movies'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = query("SELECT * FROM users WHERE username=%s AND password=%s",
                     (username, hash_pw(password)), fetchone=True)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = bool(user['is_admin'])
            return redirect(url_for('admin_dashboard') if user['is_admin'] else url_for('movies'))
        flash('Invalid credentials. Please try again.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()
        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('register.html')
        existing = query("SELECT id FROM users WHERE username=%s", (username,), fetchone=True)
        if existing:
            flash('Username already taken.', 'error')
            return render_template('register.html')
        query("INSERT INTO users (username, email, password, is_admin) VALUES (%s,%s,%s,0)",
              (username, email, hash_pw(password)), commit=True)
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/movies')
@login_required
def movies():
    city = request.args.get('city', '')
    genre = request.args.get('genre', '')
    search = request.args.get('search', '')
    
    sql = "SELECT * FROM movies WHERE 1=1"
    params = []
    if genre:
        sql += " AND genre=%s"
        params.append(genre)
    if search:
        sql += " AND name LIKE %s"
        params.append(f"%{search}%")
    sql += " ORDER BY created_at DESC"
    
    all_movies = query(sql, params, fetchall=True) or []
    genres = query("SELECT DISTINCT genre FROM movies ORDER BY genre", fetchall=True) or []
    cities = query("SELECT DISTINCT location FROM theatres ORDER BY location", fetchall=True) or []
    
    return render_template('movies.html', movies=all_movies, genres=genres,
                           cities=cities, selected_city=city, selected_genre=genre, search=search)

@app.route('/shows/<int:movie_id>')
@login_required
def shows(movie_id):
    movie = query("SELECT * FROM movies WHERE id=%s", (movie_id,), fetchone=True)
    if not movie:
        return redirect(url_for('movies'))
    city = request.args.get('city', '')
    
    sql = """
        SELECT s.*, t.name as theatre_name, t.location, t.amenities
        FROM shows s JOIN theatres t ON s.theatre_id = t.id
        WHERE s.movie_id=%s AND s.show_date >= CURDATE()
    """
    params = [movie_id]
    if city:
        sql += " AND t.location=%s"
        params.append(city)
    sql += " ORDER BY s.show_date, s.show_time"
    
    all_shows = fix_show_times(query(sql, params, fetchall=True) or [])
    cities = query("SELECT DISTINCT location FROM theatres ORDER BY location", fetchall=True) or []
    
    # Group shows by date
    shows_by_date = {}
    for show in all_shows:
        date_key = show['show_date'].strftime('%Y-%m-%d')
        if date_key not in shows_by_date:
            shows_by_date[date_key] = []
        shows_by_date[date_key].append(show)
    
    return render_template('shows.html', movie=movie, shows_by_date=shows_by_date,
                           cities=cities, selected_city=city)

@app.route('/seats/<int:show_id>')
@login_required
def seats(show_id):
    show = query("""
        SELECT s.*, m.name as movie_name, m.poster, m.duration, m.language,
               t.name as theatre_name, t.location, t.screen_count
        FROM shows s
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        WHERE s.id=%s
    """, (show_id,), fetchone=True)
    
    fix_show_time(show)
    if not show:
        return redirect(url_for('movies'))
    
    # Get booked seats
    bookings = query("SELECT seats FROM bookings WHERE show_id=%s AND status='booked'",
                     (show_id,), fetchall=True) or []
    booked_seats = []
    for b in bookings:
        booked_seats.extend(json.loads(b['seats']))
    
    return render_template('seats.html', show=show, booked_seats=booked_seats)

@app.route('/confirm', methods=['POST'])
@login_required
def confirm():
    show_id = request.form.get('show_id')
    selected_seats = request.form.get('selected_seats', '')
    
    if not show_id or not selected_seats:
        flash('Please select seats.', 'error')
        return redirect(url_for('movies'))
    
    seats_list = [s.strip() for s in selected_seats.split(',') if s.strip()]
    
    show = query("""
        SELECT s.*, m.name as movie_name, m.poster, m.language, m.duration,
               t.name as theatre_name, t.location
        FROM shows s
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        WHERE s.id=%s
    """, (show_id,), fetchone=True)
    
    fix_show_time(show)
    if not show:
        return redirect(url_for('movies'))
    
    total_price = len(seats_list) * float(show['price'])
    
    session['pending_booking'] = {
        'show_id': int(show_id),
        'seats': seats_list,
        'total_price': total_price
    }
    
    return render_template('confirm.html', show=show, seats=seats_list, total_price=total_price)

@app.route('/book', methods=['POST'])
@login_required
def book():
    pending = session.get('pending_booking')
    if not pending:
        return redirect(url_for('movies'))
    
    show_id = pending['show_id']
    seats_list = pending['seats']
    total_price = pending['total_price']
    
    # Double-check seats aren't booked
    existing = query("SELECT seats FROM bookings WHERE show_id=%s AND status='booked'",
                     (show_id,), fetchall=True) or []
    booked = []
    for b in existing:
        booked.extend(json.loads(b['seats']))
    
    conflict = [s for s in seats_list if s in booked]
    if conflict:
        flash(f'Seats {", ".join(conflict)} were just booked by someone else!', 'error')
        return redirect(url_for('seats', show_id=show_id))
    
    booking_id = query(
        "INSERT INTO bookings (user_id, show_id, seats, total_price, status, booked_at) VALUES (%s,%s,%s,%s,'booked',NOW())",
        (session['user_id'], show_id, json.dumps(seats_list), total_price),
        commit=True
    )
    
    session.pop('pending_booking', None)
    return redirect(url_for('success', booking_id=booking_id))

@app.route('/success/<int:booking_id>')
@login_required
def success(booking_id):
    booking = query("""
        SELECT b.*, m.name as movie_name, m.poster, m.language, m.duration, m.genre,
               t.name as theatre_name, t.location,
               s.show_date, s.show_time, s.screen_number, s.price,
               u.username
        FROM bookings b
        JOIN shows s ON b.show_id = s.id
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        JOIN users u ON b.user_id = u.id
        WHERE b.id=%s AND b.user_id=%s
    """, (booking_id, session['user_id']), fetchone=True)
    
    fix_show_time(booking)
    if not booking:
        return redirect(url_for('movies'))
    
    booking['seats'] = json.loads(booking['seats'])
    return render_template('success.html', booking=booking)

@app.route('/my-bookings')
@login_required
def my_bookings():
    bookings = query("""
        SELECT b.*, m.name as movie_name, m.poster, m.language,
               t.name as theatre_name, t.location,
               s.show_date, s.show_time, s.screen_number
        FROM bookings b
        JOIN shows s ON b.show_id = s.id
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        WHERE b.user_id=%s ORDER BY b.booked_at DESC
    """, (session['user_id'],), fetchall=True) or []
    
    for b in bookings:
        b['seats'] = json.loads(b['seats'])
        fix_show_time(b)
    
    return render_template('my_bookings.html', bookings=bookings,today=date.today())

# ─── ADMIN ROUTES ─────────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    stats = {
        'movies': query("SELECT COUNT(*) as c FROM movies", fetchone=True)['c'],
        'theatres': query("SELECT COUNT(*) as c FROM theatres", fetchone=True)['c'],
        'shows': query("SELECT COUNT(*) as c FROM shows", fetchone=True)['c'],
        'bookings': query("SELECT COUNT(*) as c FROM bookings", fetchone=True)['c'],
        'revenue': query("SELECT COALESCE(SUM(total_price),0) as r FROM bookings WHERE status='booked'", fetchone=True)['r'],
    }
    recent_bookings = query("""
        SELECT b.*, m.name as movie_name, t.name as theatre_name, u.username,
               s.show_date, s.show_time
        FROM bookings b
        JOIN shows s ON b.show_id=s.id JOIN movies m ON s.movie_id=m.id
        JOIN theatres t ON s.theatre_id=t.id JOIN users u ON b.user_id=u.id
        ORDER BY b.booked_at DESC LIMIT 10
    """, fetchall=True) or []
    for b in recent_bookings:
        b['seats'] = json.loads(b['seats'])
        fix_show_time(b)
    return render_template('admin/dashboard.html', stats=stats, recent_bookings=recent_bookings)

@app.route('/admin/movies', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_movies():
    if request.method == 'POST':
        data = request.form
        query("""INSERT INTO movies (name, language, duration, genre, description, poster, rating, release_date)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
              (data['name'], data['language'], data['duration'], data['genre'],
               data['description'], data['poster'], data.get('rating', 0), data.get('release_date')),
              commit=True)
        flash('Movie added successfully!', 'success')
    movies_list = query("SELECT * FROM movies ORDER BY created_at DESC", fetchall=True) or []
    return render_template('admin/movies.html', movies=movies_list)

@app.route('/admin/movies/delete/<int:movie_id>', methods=['POST'])
@login_required
@admin_required
def delete_movie(movie_id):
    query("DELETE FROM movies WHERE id=%s", (movie_id,), commit=True)
    flash('Movie deleted.', 'success')
    return redirect(url_for('admin_movies'))

@app.route('/admin/theatres', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_theatres():
    if request.method == 'POST':
        data = request.form
        query("INSERT INTO theatres (name, location, screen_count, amenities) VALUES (%s,%s,%s,%s)",
              (data['name'], data['location'], data.get('screen_count', 1), data.get('amenities', '')),
              commit=True)
        flash('Theatre added!', 'success')
    theatres = query("SELECT * FROM theatres ORDER BY name", fetchall=True) or []
    return render_template('admin/theatres.html', theatres=theatres)

@app.route('/admin/shows', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_shows():
    if request.method == 'POST':
        data = request.form
        query("""INSERT INTO shows (movie_id, theatre_id, show_date, show_time, screen_number, price, total_seats)
                 VALUES (%s,%s,%s,%s,%s,%s,%s)""",
              (data['movie_id'], data['theatre_id'], data['show_date'],
               data['show_time'], data.get('screen_number', 1),
               data['price'], data.get('total_seats', 80)),
              commit=True)
        flash('Show added!', 'success')
    shows_list = fix_show_times(query("""
        SELECT s.*, m.name as movie_name, t.name as theatre_name
        FROM shows s JOIN movies m ON s.movie_id=m.id JOIN theatres t ON s.theatre_id=t.id
        ORDER BY s.show_date DESC, s.show_time
    """, fetchall=True) or [])
    movies_list = query("SELECT id, name FROM movies ORDER BY name", fetchall=True) or []
    theatres = query("SELECT id, name, location FROM theatres ORDER BY name", fetchall=True) or []
    return render_template('admin/shows.html', shows=shows_list, movies=movies_list, theatres=theatres)

# ─── API ──────────────────────────────────────────────────────────────────────

@app.route('/api/check-seats', methods=['POST'])
@login_required
def check_seats():
    data = request.json
    show_id = data.get('show_id')
    bookings = query("SELECT seats FROM bookings WHERE show_id=%s AND status='booked'",
                     (show_id,), fetchall=True) or []
    booked = []
    for b in bookings:
        booked.extend(json.loads(b['seats']))
    return jsonify({'booked_seats': booked})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
 