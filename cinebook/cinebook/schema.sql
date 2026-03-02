-- ════════════════════════════════════════════════════════════
--  CineBook Database Schema
-- ════════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS cinebook CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cinebook;

-- Users
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120),
    password VARCHAR(256) NOT NULL,
    is_admin TINYINT(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Movies
CREATE TABLE IF NOT EXISTS movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    language VARCHAR(50) NOT NULL,
    duration INT NOT NULL COMMENT 'in minutes',
    genre VARCHAR(100) NOT NULL,
    description TEXT,
    poster VARCHAR(500),
    rating DECIMAL(3,1) DEFAULT 8.0,
    release_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Theatres
CREATE TABLE IF NOT EXISTS theatres (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    location VARCHAR(100) NOT NULL,
    screen_count INT DEFAULT 1,
    amenities VARCHAR(300)
);

-- Shows
CREATE TABLE IF NOT EXISTS shows (
    id INT AUTO_INCREMENT PRIMARY KEY,
    movie_id INT NOT NULL,
    theatre_id INT NOT NULL,
    show_date DATE NOT NULL,
    show_time TIME NOT NULL,
    screen_number INT DEFAULT 1,
    price DECIMAL(8,2) NOT NULL,
    total_seats INT DEFAULT 80,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
    FOREIGN KEY (theatre_id) REFERENCES theatres(id) ON DELETE CASCADE
);

-- Bookings
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    show_id INT NOT NULL,
    seats JSON NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    status ENUM('booked','cancelled') DEFAULT 'booked',
    booked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (show_id) REFERENCES shows(id)
);

-- ════════════════════════════════════════════════════════════
--  Seed Data
-- ════════════════════════════════════════════════════════════

-- Admin user (password: admin123)
INSERT INTO users (username, email, password, is_admin) VALUES
('admin', 'admin@cinebook.com', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 1)
ON DUPLICATE KEY UPDATE id=id;

-- Movies (using public poster URLs)
INSERT INTO movies (name, language, duration, genre, description, poster, rating, release_date) VALUES
('Interstellar', 'English', 169, 'Sci-Fi', 'A team of explorers travel through a wormhole in space in an attempt to ensure humanitys survival.', 'https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg', 8.6, '2014-11-07'),
('Inception', 'English', 148, 'Thriller', 'A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea.', 'https://image.tmdb.org/t/p/w500/9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg', 8.8, '2010-07-16'),
('Avatar: The Way of Water', 'English', 192, 'Action', 'Jake Sully lives with his newfound family formed on the planet of Pandora, facing new threats.', 'https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg', 7.6, '2022-12-16'),
('Pushpa 2: The Rule', 'Telugu', 179, 'Action', 'Pushpa Raj faces a fierce battle against the law and rival forces as he expands his sandalwood empire.', 'https://image.tmdb.org/t/p/w500/kK4vKS8HKSxUVRNQCG7Oer9YioD.jpg', 8.2, '2024-12-05'),
('Kalki 2898-AD', 'Telugu', 181, 'Sci-Fi', 'A dystopian future story blending mythology and science fiction in an epic scale.', 'https://image.tmdb.org/t/p/w500/1E5baAaEse26fej7uHcjOgEE2t2.jpg', 7.9, '2024-06-27'),
('The Dark Knight', 'English', 152, 'Action', 'When the menace known as the Joker wreaks havoc and chaos on Gotham, Batman must accept one of the greatest psychological tests.', 'https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg', 9.0, '2008-07-18'),
('RRR', 'Telugu', 187, 'Action', 'A fictional story about two legendary revolutionaries and their journey far away from home.', 'https://image.tmdb.org/t/p/w500/nEufeZa1ZM7RFc2bj1FQQSkRKNI.jpg', 7.9, '2022-03-25'),
('Dune: Part Two', 'English', 166, 'Sci-Fi', 'Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators.', 'https://image.tmdb.org/t/p/w500/1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg', 8.5, '2024-03-01')
ON DUPLICATE KEY UPDATE id=id;

-- Theatres
INSERT INTO theatres (name, location, screen_count, amenities) VALUES
('PVR Cinemas - Phoenix', 'Chennai', 8, 'Dolby Atmos,4K,Recliner'),
('INOX - Express Avenue', 'Chennai', 6, 'Dolby,4K,IMAX'),
('Rohini Silver Screens', 'Chennai', 4, 'Dolby Digital,4K'),
('PVR Cinemas - Orion', 'Bangalore', 10, 'IMAX,Dolby Atmos,4DX'),
('INOX - Mantri Mall', 'Bangalore', 7, 'Dolby,4K,Recliner'),
('PVR - Phoenix Palassio', 'Lucknow', 8, 'Dolby Atmos,4K'),
('Cinepolis - DLF', 'Delhi', 9, 'IMAX,Dolby Atmos'),
('PVR - Juhu', 'Mumbai', 6, 'Dolby,4K,Gold Class')
ON DUPLICATE KEY UPDATE id=id;

-- Shows (next 7 days)
INSERT INTO shows (movie_id, theatre_id, show_date, show_time, screen_number, price, total_seats) VALUES
(1, 1, CURDATE(), '10:00:00', 1, 250, 80),
(1, 1, CURDATE(), '14:00:00', 1, 280, 80),
(1, 1, CURDATE(), '19:30:00', 2, 320, 80),
(2, 1, CURDATE(), '11:00:00', 3, 260, 80),
(2, 2, CURDATE(), '15:00:00', 1, 290, 80),
(3, 2, CURDATE(), '10:30:00', 2, 300, 80),
(3, 2, CURDATE(), '18:00:00', 2, 350, 80),
(4, 3, CURDATE(), '09:30:00', 1, 220, 80),
(4, 3, CURDATE(), '13:30:00', 1, 240, 80),
(4, 3, CURDATE(), '20:00:00', 2, 280, 80),
(5, 1, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:00:00', 4, 270, 80),
(5, 2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '14:30:00', 3, 300, 80),
(6, 4, CURDATE(), '11:00:00', 1, 350, 80),
(6, 4, CURDATE(), '20:00:00', 1, 400, 80),
(7, 5, CURDATE(), '10:00:00', 2, 280, 80),
(7, 5, CURDATE(), '16:00:00', 2, 310, 80),
(8, 6, CURDATE(), '12:00:00', 1, 290, 80),
(8, 7, CURDATE(), '19:00:00', 3, 320, 80),
(1, 4, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00', 5, 300, 80),
(2, 5, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '11:30:00', 1, 280, 80)
ON DUPLICATE KEY UPDATE id=id;
