-- ============================================================
-- PROJECT: Personal Subscription Manager
-- FILE: database.sql
-- DESCRIPTION: Creates database, tables, and sample data
-- ============================================================


-- ============================================================
-- PART 1: CREATE THE DATABASE
-- ============================================================

-- Drop database if it already exists (fresh start)
-- This is useful when you're rebuilding the project
DROP DATABASE IF EXISTS subscription_manager;

-- Create a new database called 'subscription_manager'
CREATE DATABASE subscription_manager;

-- Tell MySQL to USE this database for all future commands
-- (Without this, MySQL doesn't know which database to work in)
USE subscription_manager;


-- ============================================================
-- PART 2: CREATE THE 'users' TABLE
-- ============================================================

CREATE TABLE users (

    -- user_id: A unique number for each user
    -- INT = whole number
    -- AUTO_INCREMENT = MySQL automatically adds 1, 2, 3...
    -- PRIMARY KEY = this column uniquely identifies each row
    user_id INT AUTO_INCREMENT PRIMARY KEY,

    -- username: The login name of the user
    -- VARCHAR(50) = text up to 50 characters
    -- NOT NULL = this field CANNOT be left empty
    -- UNIQUE = no two users can have the same username
    username VARCHAR(50) NOT NULL UNIQUE,

    -- password: Store the user's password
    -- VARCHAR(255) = longer text (for encrypted passwords later)
    password VARCHAR(255) NOT NULL,

    -- email: User's email address
    -- UNIQUE = no two users can have the same email
    email VARCHAR(100) NOT NULL UNIQUE,

    -- created_at: Automatically records WHEN this user was added
    -- TIMESTAMP = stores date and time
    -- DEFAULT CURRENT_TIMESTAMP = auto-fills with current time
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);

-- Confirm table was created
SELECT 'users table created successfully!' AS Message;


-- ============================================================
-- PART 3: CREATE THE 'subscriptions' TABLE
-- ============================================================

CREATE TABLE subscriptions (

    -- sub_id: Unique ID for each subscription
    sub_id INT AUTO_INCREMENT PRIMARY KEY,

    -- user_id: Links this subscription to a specific user
    -- This is a FOREIGN KEY → connects to users table
    user_id INT NOT NULL,

    -- service_name: Name of the service (Netflix, Spotify, etc.)
    service_name VARCHAR(100) NOT NULL,

    -- category: Type of service (Entertainment, Music, etc.)
    -- DEFAULT 'General' = if not provided, use 'General'
    category VARCHAR(50) DEFAULT 'General',

    -- cost: Monthly cost of the subscription
    -- DECIMAL(10, 2) = number with up to 2 decimal places
    -- Example: 499.00, 179.99
    cost DECIMAL(10, 2) NOT NULL,

    -- billing_date: The next date this subscription renews
    -- DATE = stores only date (YYYY-MM-DD format)
    billing_date DATE NOT NULL,

    -- status: Is the subscription currently active or not?
    -- ENUM = only allows specific values (like a dropdown)
    status ENUM('active', 'inactive') DEFAULT 'active',

    -- notes: Any extra notes the user wants to add
    -- TEXT = longer text field, can be empty (NULL)
    notes TEXT,

    -- created_at: When this subscription was added
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- FOREIGN KEY CONSTRAINT:
    -- user_id in THIS table must match a user_id in users table
    -- ON DELETE CASCADE = if a user is deleted, their subscriptions
    --                     are automatically deleted too
    CONSTRAINT fk_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE

);

-- Confirm table was created
SELECT 'subscriptions table created successfully!' AS Message;


-- ============================================================
-- PART 4: INSERT SAMPLE DATA INTO 'users' TABLE
-- ============================================================

-- INSERT INTO = adds new rows into a table
-- We specify which columns we're filling, then the VALUES

INSERT INTO users (username, password, email) VALUES
('rahul_sharma', 'password123', 'rahul@gmail.com'),
('priya_patel',  'mypassword',  'priya@gmail.com'),
('amit_verma',   'pass456',     'amit@gmail.com');

-- Confirm users were added
SELECT 'Sample users inserted!' AS Message;

-- View all users to verify
SELECT * FROM users;


-- ============================================================
-- PART 5: INSERT SAMPLE DATA INTO 'subscriptions' TABLE
-- ============================================================

-- We're adding 10 sample subscriptions for user 1 and 2
-- user_id=1 is rahul_sharma, user_id=2 is priya_patel

INSERT INTO subscriptions 
    (user_id, service_name, category, cost, billing_date, status, notes) 
VALUES

-- Rahul's subscriptions (user_id = 1)
(1, 'Netflix',       'Entertainment', 649.00,  '2025-05-10', 'active',   'Family plan - 4 screens'),
(1, 'Spotify',       'Music',         119.00,  '2025-05-05', 'active',   'Student discount applied'),
(1, 'Amazon Prime',  'Entertainment', 299.00,  '2025-05-15', 'active',   'Includes free delivery'),
(1, 'YouTube Premium','Entertainment',189.00,  '2025-05-20', 'active',   'No ads + background play'),
(1, 'Microsoft 365', 'Productivity',  420.00,  '2025-06-01', 'active',   'Office apps + 1TB OneDrive'),

-- Priya's subscriptions (user_id = 2)
(2, 'Disney+ Hotstar','Entertainment', 299.00, '2025-05-12', 'active',   'Mobile only plan'),
(2, 'Apple Music',   'Music',          99.00,  '2025-05-08', 'active',   'Individual plan'),
(2, 'Canva Pro',     'Design',        499.00,  '2025-05-25', 'active',   'Annual plan monthly cost'),
(2, 'Zoom',          'Productivity',  1300.00, '2025-06-10', 'inactive', 'Not using much anymore'),
(2, 'LinkedIn Premium','Career',      2500.00, '2025-05-30', 'active',   'Job search mode');

-- Confirm subscriptions were added
SELECT 'Sample subscriptions inserted!' AS Message;

-- View all subscriptions to verify
SELECT * FROM subscriptions;


-- ============================================================
-- PART 6: USEFUL QUERIES TO VERIFY YOUR DATA
-- ============================================================

-- Query 1: See all subscriptions with the user's name
-- This uses JOIN to combine data from both tables
SELECT 
    u.username,           -- From users table
    s.service_name,       -- From subscriptions table
    s.category,
    s.cost,
    s.billing_date,
    s.status
FROM subscriptions s
JOIN users u ON s.user_id = u.user_id   -- Match user_id in both tables
ORDER BY s.billing_date ASC;            -- Sort by soonest billing date


-- Query 2: Total monthly cost per user
SELECT 
    u.username,
    SUM(s.cost) AS total_monthly_cost    -- SUM adds up all costs
FROM subscriptions s
JOIN users u ON s.user_id = u.user_id
WHERE s.status = 'active'               -- Only count active subscriptions
GROUP BY u.username;                    -- Group results by user


-- Query 3: Subscriptions billing in the next 7 days (Reminder feature!)
SELECT 
    service_name,
    cost,
    billing_date,
    DATEDIFF(billing_date, CURDATE()) AS days_until_billing
FROM subscriptions
WHERE 
    billing_date BETWEEN CURDATE() 
    AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)  -- Next 7 days
    AND status = 'active'
ORDER BY billing_date ASC;


-- Query 4: Count subscriptions by category
SELECT 
    category,
    COUNT(*) AS total_subscriptions,
    SUM(cost) AS category_total_cost
FROM subscriptions
WHERE status = 'active'
GROUP BY category
ORDER BY category_total_cost DESC;

-- ============================================================
-- DATABASE SETUP COMPLETE!
-- ============================================================
SELECT '✅ Database setup complete! Ready to use.' AS FinalMessage;