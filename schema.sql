CREATE DATABASE IF NOT EXISTS placement_hub;
USE placement_hub;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    college VARCHAR(150) NOT NULL,
    branch VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_stats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    tests_completed INT DEFAULT 0,
    coding_solved INT DEFAULT 0,
    aptitude_total_score INT DEFAULT 0,
    aptitude_best_score INT DEFAULT 0,
    interview_progress INT DEFAULT 0,
    daily_streak INT DEFAULT 0,
    last_activity_date DATE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS coding_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    difficulty ENUM('Easy', 'Medium', 'Hard') NOT NULL,
    problem_statement TEXT NOT NULL,
    sample_input TEXT NOT NULL,
    sample_output TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_coding_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    question_id INT NOT NULL,
    solved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES coding_questions(id) ON DELETE CASCADE,
    UNIQUE KEY unique_solve (user_id, question_id)
);

-- Insert dummy data for immediate testing
INSERT IGNORE INTO coding_questions (id, topic, title, difficulty, problem_statement, sample_input, sample_output) VALUES 
(1, 'Arrays', 'Two Sum', 'Easy', 'Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.', 'nums = [2,7,11,15], target = 9', '[0,1]'),
(2, 'Strings', 'Reverse String', 'Easy', 'Write a function that reverses a string. The input string is given as an array of characters s.', 's = ["h","e","l","l","o"]', '["o","l","l","e","h"]'),
(3, 'Linked Lists', 'Reverse Linked List', 'Easy', 'Given the head of a singly linked list, reverse the list, and return the reversed list.', 'head = [1,2,3,4,5]', '[5,4,3,2,1]'),
(4, 'Trees', 'Maximum Depth of Binary Tree', 'Easy', 'Given the root of a binary tree, return its maximum depth.', 'root = [3,9,20,null,null,15,7]', '3'),
(5, 'Graphs', 'Number of Islands', 'Medium', 'Given an m x n 2D binary grid grid which represents a map of 1s (land) and 0s (water), return the number of islands.', 'grid = [\n  ["1","1","1","1","0"],\n  ["1","1","0","1","0"],\n  ["1","1","0","0","0"],\n  ["0","0","0","0","0"]\n]', '1');

CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    company_name VARCHAR(150) NOT NULL,
    role VARCHAR(150) NOT NULL,
    stage ENUM('Applied', 'Shortlisted', 'Online Test', 'Technical 1', 'Technical 2', 'HR Round', 'Offer', 'Rejected') DEFAULT 'Applied',
    applied_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hr_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_text TEXT NOT NULL,
    sample_answer TEXT,
    tips TEXT
);

CREATE TABLE IF NOT EXISTS user_hr_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    question_id INT NOT NULL,
    is_prepared BOOLEAN DEFAULT FALSE,
    notes TEXT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES hr_questions(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_hr (user_id, question_id)
);

CREATE TABLE IF NOT EXISTS interview_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject VARCHAR(100) NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_bookmarks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    question_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES interview_questions(id) ON DELETE CASCADE,
    UNIQUE KEY unique_bookmark (user_id, question_id)
);

CREATE TABLE IF NOT EXISTS user_roadmaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    company_name VARCHAR(100) NOT NULL,
    days_available INT NOT NULL,
    skill_level VARCHAR(50) NOT NULL,
    roadmap_data JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS test_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    score INT NOT NULL,
    total_questions INT NOT NULL,
    percentage DECIMAL(5,2) NOT NULL,
    analysis_data JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO hr_questions (id, question_text) VALUES 
(1, 'Tell me about yourself.'),
(2, 'Why do you want to work for this company?'),
(3, 'What are your greatest strengths and weaknesses?'),
(4, 'Describe a time you faced a difficult challenge and how you overcame it.'),
(5, 'Where do you see yourself in 5 years?');
