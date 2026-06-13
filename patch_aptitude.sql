USE placement_hub;

-- Alter user_stats table to use the new scoring logic
ALTER TABLE user_stats CHANGE aptitude_score aptitude_total_score INT DEFAULT 0;
ALTER TABLE user_stats ADD COLUMN aptitude_best_score INT DEFAULT 0;

-- Create the new aptitude questions table
CREATE TABLE IF NOT EXISTS aptitude_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(50) NOT NULL,
    question_text TEXT NOT NULL,
    option_a VARCHAR(255) NOT NULL,
    option_b VARCHAR(255) NOT NULL,
    option_c VARCHAR(255) NOT NULL,
    option_d VARCHAR(255) NOT NULL,
    correct_option CHAR(1) NOT NULL,
    explanation TEXT
);

-- Seed data for testing
INSERT IGNORE INTO aptitude_questions (id, category, question_text, option_a, option_b, option_c, option_d, correct_option, explanation) VALUES 
(1, 'Quantitative', 'What is the next number in the series: 2, 6, 12, 20, ?', '28', '30', '32', '36', 'B', 'The differences are 4, 6, 8. So the next difference is 10. 20 + 10 = 30.'),
(2, 'Logical Reasoning', 'If A is the brother of B; B is the sister of C; and C is the father of D, how D is related to A?', 'Brother', 'Sister', 'Nephew', 'Cannot be determined', 'D', 'The gender of D is not specified, so we cannot determine if D is a nephew or a niece.'),
(3, 'Verbal Ability', 'Choose the correct synonym for "ABUNDANT".', 'Scarce', 'Plentiful', 'Rare', 'Little', 'B', 'Abundant means existing or available in large quantities; plentiful.'),
(4, 'Data Interpretation', 'If a pie chart shows 36 degrees for category X, what percentage does it represent?', '10%', '20%', '36%', '15%', 'A', 'A full circle is 360 degrees, which is 100%. Therefore, 36 degrees is (36/360)*100 = 10%.');
