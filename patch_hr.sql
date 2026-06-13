USE placement_hub;

-- Add new columns
ALTER TABLE hr_questions 
ADD COLUMN sample_answer TEXT,
ADD COLUMN tips TEXT;

-- Update the existing questions with sample answers and tips
UPDATE hr_questions SET 
sample_answer = 'I am a recent computer science graduate with a strong foundation in backend development and database management. During my studies, I built several full-stack projects, including a placement preparation hub, where I learned how to manage complex state and RESTful APIs. I am passionate about writing clean, maintainable code and am looking for an opportunity where I can contribute to a highly collaborative engineering team.',
tips = 'Keep it concise (1-2 minutes). Focus on your professional journey, highlight 1-2 relevant achievements or projects, and conclude with why you are excited about this specific role.'
WHERE id = 1;

UPDATE hr_questions SET 
sample_answer = 'I want to work for this company because I have been following your recent pivot toward AI-driven enterprise solutions, and it aligns perfectly with my background in machine learning and data infrastructure. I admire the culture of continuous learning you promote, and I believe my proactive approach to problem-solving would make me a great fit for your backend team.',
tips = 'Research the company thoroughly before the interview. Mention specific products, recent news, or company values. Never say "because I need a job" or "because it pays well".'
WHERE id = 2;

UPDATE hr_questions SET 
sample_answer = 'My greatest strength is my ability to learn new technologies quickly. For instance, I picked up React and built a functioning dashboard in just a week for my final project. My weakness is that I sometimes focus too much on the details, which can slow me down. However, I have started using time-boxing techniques to ensure I deliver features on schedule without getting bogged down in perfectionism.',
tips = 'For strengths, provide a specific example. For weaknesses, be honest but always show how you are actively working to improve or manage it.'
WHERE id = 3;

UPDATE hr_questions SET 
sample_answer = 'In my final year group project, two team members dropped out unexpectedly, leaving us with half the workforce and the same deadline. Instead of panicking, I reorganized the tasks, prioritized the core MVP features, and set up daily standups. By communicating transparently with our professor and working extra hours, we delivered a fully functional application on time.',
tips = 'Use the STAR method (Situation, Task, Action, Result). Focus heavily on the "Action" you took and ensure the "Result" is positive and measurable.'
WHERE id = 4;

UPDATE hr_questions SET 
sample_answer = 'In five years, I see myself as a Senior Backend Engineer. I want to have mastered scalable cloud architecture and hopefully be in a position where I can mentor junior developers. I know this company offers excellent leadership tracks, and I am excited to grow my career here long-term.',
tips = 'Show ambition, but keep it realistic and aligned with the role you are applying for. Reassure the employer that you plan to stay and grow with their company.'
WHERE id = 5;
