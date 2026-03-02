# 🎬 CineBook — Movie Ticket Booking App

A full-stack BookMyShow-inspired movie ticket booking web application built with **Flask + MySQL**.

---

## 🏗️ Project Structure

```
cinebook/
├── app.py                  # Main Flask application (routes, logic, DB queries)
├── requirements.txt        # Python dependencies
├── schema.sql              # MySQL database schema + seed data
├── README.md               # This file
│
├── static/
│   ├── css/
│   │   └── style.css       # All styles (dark cinema theme)
│   └── js/
│       └── main.js         # Client-side JS (interactivity, animations)
│
└── templates/
    ├── base.html           # Base layout (navbar, flash messages, footer)
    ├── login.html          # /login — User login page
    ├── register.html       # /register — New account page
    ├── movies.html         # /movies — Movie listing with filters
    ├── shows.html          # /shows/<movie_id> — Showtimes by date/theatre
    ├── seats.html          # /seats/<show_id> — Interactive seat grid
    ├── confirm.html        # /confirm — Booking review + payment demo
    ├── success.html        # /success/<booking_id> — Ticket confirmation
    ├── my_bookings.html    # /my-bookings — User booking history
    └── admin/
        ├── dashboard.html  # /admin — Admin stats + recent bookings
        ├── movies.html     # /admin/movies — Add/delete movies
        ├── theatres.html   # /admin/theatres — Add theatres
        └── shows.html      # /admin/shows — Add showtimes
```

---

## 🗄️ Database Schema

### `users`
| Column | Type | Description |
|--------|------|-------------|
| id | INT PK | Auto-increment ID |
| username | VARCHAR(80) | Unique login name |
| email | VARCHAR(120) | Optional email |
| password | VARCHAR(256) | SHA-256 hashed password |
| is_admin | TINYINT(1) | 1 = Admin, 0 = Regular user |

### `movies`
| Column | Type | Description |
|--------|------|-------------|
| id | INT PK | Movie ID |
| name | VARCHAR(200) | Movie title |
| language | VARCHAR(50) | Tamil / English / Telugu etc. |
| duration | INT | Duration in minutes |
| genre | VARCHAR(100) | Action / Sci-Fi / Drama etc. |
| description | TEXT | Movie synopsis |
| poster | VARCHAR(500) | URL to poster image |
| rating | DECIMAL(3,1) | IMDb-style rating |
| release_date | DATE | Release date |

### `theatres`
| Column | Type | Description |
|--------|------|-------------|
| id | INT PK | Theatre ID |
| name | VARCHAR(200) | Theatre name |
| location | VARCHAR(100) | City |
| screen_count | INT | Number of screens |
| amenities | VARCHAR(300) | Dolby, IMAX, 4K, etc. |

### `shows`
| Column | Type | Description |
|--------|------|-------------|
| id | INT PK | Show ID |
| movie_id | FK | Reference to movies |
| theatre_id | FK | Reference to theatres |
| show_date | DATE | Date of show |
| show_time | TIME | Start time |
| screen_number | INT | Which screen |
| price | DECIMAL | Price per seat |
| total_seats | INT | Total capacity (default 80) |

### `bookings`
| Column | Type | Description |
|--------|------|-------------|
| id | INT PK | Booking ID |
| user_id | FK | Reference to users |
| show_id | FK | Reference to shows |
| seats | JSON | Array of seat IDs e.g. ["A1","A2"] |
| total_price | DECIMAL | Total amount paid |
| status | ENUM | 'booked' or 'cancelled' |
| booked_at | TIMESTAMP | When booked |

---

## ⚙️ How Each File Works

### `app.py`
- **Flask app factory** with secret key for sessions
- `get_db()` — creates MySQL connection using `mysql-connector-python`
- `query()` — universal query helper (fetchone/fetchall/commit)
- `hash_pw()` — SHA-256 password hashing (no plain text storage)
- **`@login_required`** — decorator that redirects to `/login` if no session
- **`@admin_required`** — decorator for admin-only routes
- Routes: `/login`, `/register`, `/movies`, `/shows/<id>`, `/seats/<id>`, `/confirm`, `/book`, `/success/<id>`, `/my-bookings`
- Admin routes: `/admin`, `/admin/movies`, `/admin/theatres`, `/admin/shows`
- `/api/check-seats` — JSON API polled every 30s to prevent double-booking

### `static/css/style.css`
- Full dark cinema theme using CSS custom properties (variables)
- No external CSS framework — pure custom CSS
- Fonts: **Bebas Neue** (display headers), **Cinzel** (logo), **Inter** (body)
- Color palette: Deep navy bg · Electric red (#e94560) · Gold (#f0c040) · Green (#00b894)
- Features: sticky navbar, animated movie cards, floating seat grid, sticky booking bar, ticket card with perforation effect, confetti on success, print-ready ticket

### `static/js/main.js`
- Mobile nav toggle
- Password visibility toggle
- Auto-dismiss flash messages after 4s
- Payment option selector with visual state
- Ripple click effect on CTA buttons
- Image lazy load fade-in
- Keyboard shortcut: `Esc` closes modals/flash

### `templates/base.html`
- Sticky navbar with user avatar, logout, admin badge
- Flash message display (success/error) with auto-dismiss
- Includes Google Fonts, CSS, and JS
- `{% block content %}` for page-specific content

### `templates/seats.html`
- 10×10 seat grid (rows A–J, columns 1–10)
- Red = selected, gray = booked, default = available
- Max 8 seats per booking enforced client-side
- Sticky bottom summary bar slides up when seats are selected
- Real-time seat refresh via `/api/check-seats` every 30 seconds
- On submit: validates server-side for double-booking race conditions

### `templates/success.html`
- JavaScript confetti animation on page load
- QR code mockup generated via CSS grid
- Print-ready: hides nav/footer/buttons via `@media print`

---

## 🚀 Setup Instructions

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up MySQL
```bash
mysql -u root -p < schema.sql
```

### 3. Configure DB password in `app.py`
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD_HERE',  # ← Change this
    'database': 'cinebook',
}
```

### 4. Run the app
```bash
python app.py
```

Open: **http://localhost:5000**

---

## 🔑 Default Login

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |

Register a new user at `/register`

---

## 🎯 Features

- ✅ Login / Signup with password hashing
- ✅ Movie browsing with search, genre & city filters  
- ✅ Show listings grouped by date & theatre
- ✅ Amenity badges (IMAX, Dolby, 4K, etc.)
- ✅ Interactive seat grid (10×10) with real-time updates
- ✅ Double-booking prevention (server + 30s client poll)
- ✅ Booking confirmation with fake payment options
- ✅ Ticket page with QR code, barcode & confetti
- ✅ My Bookings history page
- ✅ Admin dashboard with stats, revenue tracker
- ✅ Admin: add/delete movies, theatres, shows
- ✅ Responsive mobile design
- ✅ Print-ready ticket

---

## 🛡️ Security

- Passwords stored as SHA-256 hashes (never plain text)
- Session-based auth with server secret key
- SQL injection prevented via parameterized queries
- Admin routes protected by decorator
- Double booking prevented server-side with re-check before insert
