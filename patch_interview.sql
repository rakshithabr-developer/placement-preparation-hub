USE placement_hub;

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
    question_text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_hr_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    question_id INT NOT NULL,
    is_prepared BOOLEAN DEFAULT FALSE,
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES hr_questions(id) ON DELETE CASCADE,
    UNIQUE KEY unique_hr_prep (user_id, question_id)
);

INSERT IGNORE INTO hr_questions (id, question_text) VALUES 
(1, 'Tell me about yourself.'),
(2, 'Why do you want to work for this company?'),
(3, 'What are your greatest strengths and weaknesses?'),
(4, 'Describe a time you faced a difficult challenge and how you overcame it.'),
(5, 'Where do you see yourself in 5 years?');
