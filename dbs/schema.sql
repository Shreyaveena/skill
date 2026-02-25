-- ============================================================
-- Skill Exchange System - Database Schema
-- Run this file in MySQL to set up the database
-- ============================================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS skill_exchange_db;

-- Step 2: Select the database
USE skill_exchange_db;

-- ============================================================
-- TABLE 1: Users
-- Stores everyone who registers on the platform
-- ============================================================
CREATE TABLE IF NOT EXISTS Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,   -- Unique ID for each user (auto-assigned)
    name VARCHAR(100) NOT NULL,               -- Full name
    email VARCHAR(150) NOT NULL UNIQUE,       -- Email must be unique
    password VARCHAR(255) NOT NULL,           -- Hashed password (never store plain text!)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- When the account was created
);

-- ============================================================
-- TABLE 2: Skills
-- A master list of all skills available in the system
-- ============================================================
CREATE TABLE IF NOT EXISTS Skills (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,  -- Unique ID for each skill
    skill_name VARCHAR(100) NOT NULL UNIQUE,  -- e.g., "Python", "Guitar"
    category VARCHAR(100) NOT NULL            -- e.g., "Programming", "Music"
);

-- ============================================================
-- TABLE 3: User_Skills (Many-to-Many Relationship)
-- Links users to the skills they know
-- One user can have many skills; one skill can belong to many users
-- ============================================================
CREATE TABLE IF NOT EXISTS User_Skills (
    user_skill_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,                     -- Which user
    skill_id INT NOT NULL,                    -- Which skill
    proficiency VARCHAR(50) DEFAULT 'Beginner', -- Beginner / Intermediate / Expert
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES Skills(skill_id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_skill (user_id, skill_id)  -- A user can't add same skill twice
);

-- ============================================================
-- TABLE 4: Skill_Requests
-- When User A wants to exchange a skill with User B
-- ============================================================
CREATE TABLE IF NOT EXISTS Skill_Requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,                   -- Who is sending the request
    receiver_id INT NOT NULL,                 -- Who is receiving the request
    offered_skill_id INT NOT NULL,            -- What skill the sender offers
    requested_skill_id INT NOT NULL,          -- What skill the sender wants in return
    status ENUM('Pending', 'Accepted', 'Rejected') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (offered_skill_id) REFERENCES Skills(skill_id) ON DELETE CASCADE,
    FOREIGN KEY (requested_skill_id) REFERENCES Skills(skill_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 5: Reviews
-- After an exchange, users can rate and comment
-- ============================================================
CREATE TABLE IF NOT EXISTS Reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,                  -- Which exchange this review is for
    reviewer_id INT NOT NULL,                 -- Who wrote the review
    reviewed_id INT NOT NULL,                 -- Who is being reviewed
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),  -- 1 to 5 stars
    comment TEXT,                             -- Optional written review
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES Skill_Requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- ============================================================
-- Sample data to test the system
-- ============================================================
INSERT INTO Skills (skill_name, category) VALUES
('Python', 'Programming'),
('Web Design', 'Design'),
('Guitar', 'Music'),
('Cooking', 'Lifestyle'),
('Photoshop', 'Design'),
('English Tutoring', 'Education'),
('Excel', 'Productivity'),
('Yoga', 'Fitness');

-- Done! Your database is ready.
SELECT 'Database setup complete!' AS Message;
