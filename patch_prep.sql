USE placement_hub;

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

-- Insert Sample Data
INSERT IGNORE INTO interview_questions (id, subject, question, answer) VALUES 
(1, 'C', 'What is a pointer in C?', 'A pointer is a variable that stores the memory address of another variable as its value.'),
(2, 'C', 'What is a dangling pointer?', 'A dangling pointer is a pointer that points to a memory location that has already been freed or deleted.'),
(3, 'C++', 'What is the difference between malloc() and new?', 'malloc() is a function that allocates memory but does not call the constructor. new is an operator that allocates memory and also calls the constructor.'),
(4, 'Java', 'What is the difference between JDK, JRE, and JVM?', 'JDK is the full development kit. JRE is the runtime environment. JVM is the virtual machine that actually executes the bytecode.'),
(5, 'Java', 'Is Java 100% Object-Oriented?', 'No, Java is not 100% object-oriented because it supports primitive data types like int, byte, char, etc., which are not objects.'),
(6, 'Python', 'What are decorators in Python?', 'A decorator is a design pattern in Python that allows a user to add new functionality to an existing object without modifying its structure, usually implemented as callable functions.'),
(7, 'DBMS', 'What is normalization?', 'Normalization is the process of organizing data in a database to reduce redundancy and improve data integrity.'),
(8, 'Operating Systems', 'What is a deadlock?', 'Deadlock is a situation where a set of processes are blocked because each process is holding a resource and waiting for another resource acquired by some other process.'),
(9, 'Computer Networks', 'What is the OSI model?', 'The OSI (Open Systems Interconnection) model is a conceptual framework used to describe the functions of a networking system across 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application.'),
(10, 'OOP', 'Explain the four pillars of OOP.', '1. Encapsulation: Hiding internal state. 2. Abstraction: Hiding implementation details. 3. Inheritance: Reusing code from a parent class. 4. Polymorphism: Objects of different types can be treated as objects of a common base class.');
