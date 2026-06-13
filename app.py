from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import subprocess
import tempfile
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db_connection
from datetime import date, timedelta

def update_daily_streak(user_id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT daily_streak, last_activity_date FROM user_stats WHERE user_id = %s", (user_id,))
                stats = cursor.fetchone()
                
                if stats:
                    streak = stats['daily_streak']
                    last_date = stats['last_activity_date']
                    today = date.today()
                    
                    if not last_date:
                        new_streak = 1
                        flash("🔥 First activity logged! You're on a 1-day streak!", "success")
                    elif last_date == today:
                        new_streak = streak
                    elif last_date == today - timedelta(days=1):
                        new_streak = streak + 1
                        flash(f"🔥 Activity logged! You're on a {new_streak}-day streak!", "success")
                    else:
                        new_streak = 1
                        flash("🔥 Welcome back! Your daily streak has been reset to 1.", "success")
                        
                    if not last_date or last_date != today:
                        cursor.execute("""
                            UPDATE user_stats 
                            SET daily_streak = %s, last_activity_date = %s 
                            WHERE user_id = %s
                        """, (new_streak, today, user_id))
                        conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error in update_daily_streak: {e}")
        finally:
            conn.close()

def update_interview_score(user_id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Weighted scoring logic
                weights = {
                    'Applied': 1,
                    'Shortlisted': 3,
                    'Online Test': 5,
                    'Technical 1': 7,
                    'Technical 2': 10,
                    'HR Round': 12,
                    'Offer': 20,
                    'Rejected': 1
                }
                cursor.execute("SELECT stage FROM applications WHERE user_id = %s", (user_id,))
                applications = cursor.fetchall()
                
                total_score = sum([weights.get(app['stage'], 0) for app in applications])
                
                cursor.execute("""
                    UPDATE user_stats 
                    SET interview_progress = %s 
                    WHERE user_id = %s
                """, (total_score, user_id))
                conn.commit()
        finally:
            conn.close()

app = Flask(__name__)
# Secret key is required for securely signing the session cookie
app.secret_key = 'your_super_secret_key_change_this_in_production'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please log in as an administrator.', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        college = request.form['college']
        branch = request.form['branch']

        # Basic validation
        if not name or not email or not password or not college or not branch:
            flash('Please fill out all fields.', 'error')
            return redirect(url_for('register'))

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return redirect(url_for('register'))

        try:
            with conn.cursor() as cursor:
                # Check if email exists
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
                existing_user = cursor.fetchone()
                if existing_user:
                    flash('Email address already registered.', 'error')
                    return redirect(url_for('register'))

                # Hash the password for security
                hashed_password = generate_password_hash(password)

                # Insert new user
                cursor.execute(
                    "INSERT INTO users (name, email, password, college, branch) VALUES (%s, %s, %s, %s, %s)",
                    (name, email, hashed_password, college, branch)
                )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'An error occurred: {str(e)}', 'error')
            return redirect(url_for('register'))
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if not email or not password:
            flash('Please enter both email and password.', 'error')
            return redirect(url_for('login'))

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return redirect(url_for('login'))
            
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
                user = cursor.fetchone()

                # Verify password against hash
                if user and check_password_hash(user['password'], password):
                    # Login successful, create session
                    session['user_id'] = user['id']
                    session['user_name'] = user['name']
                    flash('Logged in successfully!', 'success')
                    return redirect(url_for('home'))
                else:
                    flash('Invalid email or password.', 'error')
                    return redirect(url_for('login'))
        finally:
            conn.close()

    return render_template('login.html')

@app.route('/logout')
def logout():
    # Remove user details from session
    session.pop('user_id', None)
    session.pop('user_name', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    stats = None
    if conn:
        try:
            with conn.cursor() as cursor:
                # Get user stats
                cursor.execute("SELECT * FROM user_stats WHERE user_id = %s", (session['user_id'],))
                stats = cursor.fetchone()
                
                if not stats:
                    # Initialize default stats for new user
                    cursor.execute("""
                        INSERT INTO user_stats (user_id, tests_completed, coding_solved, aptitude_total_score, aptitude_best_score, interview_progress, daily_streak)
                        VALUES (%s, 0, 0, 0, 0, 0, 0)
                    """, (session['user_id'],))
                    conn.commit()
                    cursor.execute("SELECT * FROM user_stats WHERE user_id = %s", (session['user_id'],))
                    stats = cursor.fetchone()
        finally:
            conn.close()
            
    # Weekly progress mock data for Chart.js
    weekly_labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    weekly_data = [2, 5, 3, 7, 4, 8, 6]
            
    return render_template('dashboard.html', stats=stats, weekly_labels=weekly_labels, weekly_data=weekly_data)

@app.route('/coding')
@login_required
def coding_challenges():
    conn = get_db_connection()
    questions = []
    solved_questions = set()
    
    if conn:
        try:
            with conn.cursor() as cursor:
                # Get all questions
                cursor.execute("SELECT * FROM coding_questions ORDER BY topic, difficulty")
                questions = cursor.fetchall()
                
                # Get solved question IDs for current user
                cursor.execute("SELECT question_id FROM user_coding_progress WHERE user_id = %s", (session['user_id'],))
                solved_results = cursor.fetchall()
                solved_questions = {row['question_id'] for row in solved_results}
        finally:
            conn.close()
            
    # Group questions by topic for the template
    grouped_questions = {}
    for q in questions:
        topic = q['topic']
        if topic not in grouped_questions:
            grouped_questions[topic] = []
        
        # Add solved boolean to each question dict
        q['is_solved'] = q['id'] in solved_questions
        grouped_questions[topic].append(q)
        
    return render_template('coding.html', grouped_questions=grouped_questions)

@app.route('/coding/<int:question_id>')
@login_required
def view_coding_problem(question_id):
    conn = get_db_connection()
    question = None
    is_solved = False
    
    if conn:
        try:
            with conn.cursor() as cursor:
                # Fetch question details
                cursor.execute("SELECT * FROM coding_questions WHERE id = %s", (question_id,))
                question = cursor.fetchone()
                
                if question:
                    # Check if current user has solved it
                    cursor.execute("SELECT 1 FROM user_coding_progress WHERE user_id = %s AND question_id = %s", (session['user_id'], question_id))
                    is_solved = cursor.fetchone() is not None
        finally:
            conn.close()
            
    if not question:
        flash('Question not found.', 'error')
        return redirect(url_for('coding_challenges'))
        
    return render_template('coding_problem.html', question=question, is_solved=is_solved)

@app.route('/coding/mark_solved/<int:question_id>', methods=['POST'])
@login_required
def mark_coding_solved(question_id):
    conn = get_db_connection()
    should_update_streak = False
    if conn:
        try:
            with conn.cursor() as cursor:
                # Insert progress (IGNORE prevents error if already solved)
                cursor.execute("""
                    INSERT IGNORE INTO user_coding_progress (user_id, question_id) 
                    VALUES (%s, %s)
                """, (session['user_id'], question_id))
                
                # If a new row was inserted, increment the user's coding_solved stat
                if cursor.rowcount > 0:
                    cursor.execute("""
                        UPDATE user_stats SET coding_solved = coding_solved + 1 
                        WHERE user_id = %s
                    """, (session['user_id'],))
                    should_update_streak = True
                
            conn.commit()
            flash('Problem marked as solved! Great job!', 'success')
        except Exception as e:
            conn.rollback()
            flash('Error saving progress.', 'error')
        finally:
            conn.close()
            
    if should_update_streak:
        update_daily_streak(session['user_id'])
            
    return redirect(url_for('view_coding_problem', question_id=question_id))

@app.route('/aptitude')
@login_required
def aptitude_categories():
    categories = ['Quantitative', 'Logical Reasoning', 'Verbal Ability', 'Data Interpretation']
    return render_template('aptitude.html', categories=categories)

@app.route('/aptitude/quiz/<category>')
@login_required
def aptitude_quiz(category):
    conn = get_db_connection()
    questions = []
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, question_text, option_a, option_b, option_c, option_d FROM aptitude_questions WHERE category = %s ORDER BY RAND() LIMIT 10", (category,))
                questions = cursor.fetchall()
        finally:
            conn.close()
            
    if not questions:
        flash('No questions found for this category yet.', 'error')
        return redirect(url_for('aptitude_categories'))
        
    session['quiz_question_ids'] = [q['id'] for q in questions]
    session['quiz_category'] = category
        
    return render_template('quiz.html', category=category, questions=questions)

@app.route('/aptitude/submit', methods=['POST'])
@login_required
def aptitude_submit():
    # Pop question IDs to prevent duplicate submissions
    question_ids = session.pop('quiz_question_ids', None)
    session.pop('quiz_category', None)
    
    if not question_ids:
        flash('No active quiz found or quiz already submitted.', 'error')
        return redirect(url_for('aptitude_categories'))
    
    conn = get_db_connection()
    quiz_questions = []
    
    if conn:
        try:
            with conn.cursor() as cursor:
                format_strings = ','.join(['%s'] * len(question_ids))
                cursor.execute(f"SELECT * FROM aptitude_questions WHERE id IN ({format_strings})", tuple(question_ids))
                quiz_questions = cursor.fetchall()
        finally:
            conn.close()
            
    score = 0
    total = len(quiz_questions)
    details = []
    
    for q_data in quiz_questions:
        q_id = str(q_data['id'])
        user_ans = request.form.get(f'q_{q_id}')
        correct_ans = q_data['correct_option']
        
        is_correct = (user_ans == correct_ans)
        if is_correct:
            score += 1
            
        options_map = {
            'A': q_data['option_a'],
            'B': q_data['option_b'],
            'C': q_data['option_c'],
            'D': q_data['option_d']
        }
        
        user_ans_text = options_map.get(user_ans, 'Not Attempted')
        correct_ans_text = options_map.get(correct_ans, 'Unknown')
        
        details.append({
            'question': q_data['question_text'],
            'user_answer': f"{user_ans} - {user_ans_text}" if user_ans else "Not Attempted",
            'correct_answer': f"{correct_ans} - {correct_ans_text}",
            'explanation': q_data['explanation'],
            'is_correct': is_correct
        })
        
    # Update score in database
    conn = get_db_connection()
    should_update_streak = False
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT aptitude_total_score, aptitude_best_score, tests_completed FROM user_stats WHERE user_id = %s", (session['user_id'],))
                stats = cursor.fetchone()
                if stats:
                    new_total = stats['aptitude_total_score'] + score
                    new_best = max(stats['aptitude_best_score'], score)
                    
                    cursor.execute("""
                        UPDATE user_stats 
                        SET aptitude_total_score = %s, aptitude_best_score = %s, tests_completed = tests_completed + 1
                        WHERE user_id = %s
                    """, (new_total, new_best, session['user_id']))
                    
                    should_update_streak = True
            conn.commit()
        except Exception as e:
            conn.rollback()
        finally:
            conn.close()
            
    if should_update_streak:
        update_daily_streak(session['user_id'])
            
    # Save results to session to display on the next page
    session['quiz_result'] = {
        'score': score,
        'total': total,
        'details': details
    }
    
    print(f"Debug quiz_question_ids: {question_ids}")
    print(f"Debug quiz_result: {session['quiz_result']}")
    
    return redirect(url_for('aptitude_result'))

@app.route('/aptitude/result')
@login_required
def aptitude_result():
    result = session.get('quiz_result')
    return render_template('quiz_result.html', result=result)

@app.route('/coding/execute', methods=['POST'])
@login_required
def execute_code():
    data = request.get_json()
    code = data.get('code', '')
    question_id = data.get('question_id')
    
    if not code.strip():
        return jsonify({'status': 'error', 'error': 'Empty code block.'})
        
    conn = get_db_connection()
    sample_input = ""
    sample_output = ""
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT sample_input, sample_output FROM coding_questions WHERE id = %s", (question_id,))
                q = cursor.fetchone()
                if q:
                    sample_input = q['sample_input']
                    sample_output = q['sample_output']
        finally:
            conn.close()
            
    # Create a temporary file to hold the user's Python code
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
        temp_file.write(code)
        temp_filepath = temp_file.name

    try:
        # Run the code using our secure wrapper script with audit hooks
        # Pass sample_input to stdin
        result = subprocess.run(
            ['python', 'safe_runner.py', temp_filepath],
            input=sample_input,
            capture_output=True,
            text=True,
            timeout=2.0
        )
        
        user_output = result.stdout.strip()
        expected_output = sample_output.strip()
        error = result.stderr.strip()
        
        status = 'success' if result.returncode == 0 else 'failed'
        is_correct = False
        
        if status == 'success':
            is_correct = (user_output == expected_output)
        
        return jsonify({
            'status': status,
            'is_correct': is_correct,
            'output': user_output,
            'expected_output': expected_output,
            'error': error
        })
        
    except subprocess.TimeoutExpired:
        return jsonify({
            'status': 'failed',
            'is_correct': False,
            'output': '',
            'expected_output': sample_output.strip(),
            'error': 'Timeout Error: Your code exceeded the 2-second time limit.'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'is_correct': False,
            'output': '',
            'expected_output': sample_output.strip(),
            'error': str(e)
        })
    finally:
        # Always clean up the temporary file
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)

@app.route('/interview')
@login_required
def interview_dashboard():
    conn = get_db_connection()
    applications = []
    hr_questions = []
    
    if conn:
        try:
            with conn.cursor() as cursor:
                # Fetch applications
                cursor.execute("SELECT * FROM applications WHERE user_id = %s ORDER BY applied_date DESC", (session['user_id'],))
                applications = cursor.fetchall()
                
                # Fetch HR questions with user progress
                cursor.execute("""
                    SELECT h.id, h.question_text, COALESCE(u.is_prepared, 0) as is_prepared, u.notes 
                    FROM hr_questions h
                    LEFT JOIN user_hr_progress u ON h.id = u.question_id AND u.user_id = %s
                """, (session['user_id'],))
                hr_questions = cursor.fetchall()
        finally:
            conn.close()
            
    # Group applications by stage for the Kanban board
    stages = ['Applied', 'Shortlisted', 'Online Test', 'Technical 1', 'Technical 2', 'HR Round', 'Offer', 'Rejected']
    kanban_board = {stage: [] for stage in stages}
    
    for app in applications:
        if app['stage'] in kanban_board:
            kanban_board[app['stage']].append(app)
            
    return render_template('interview.html', kanban_board=kanban_board, stages=stages, hr_questions=hr_questions)

@app.route('/interview/application/add', methods=['POST'])
@login_required
def add_application():
    company = request.form.get('company_name')
    role = request.form.get('role')
    
    if company and role:
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO applications (user_id, company_name, role, stage, applied_date)
                        VALUES (%s, %s, %s, 'Applied', CURDATE())
                    """, (session['user_id'], company, role))
                    conn.commit()
                update_interview_score(session['user_id'])
                flash('Application added successfully!', 'success')
            except Exception as e:
                flash('Error adding application.', 'error')
            finally:
                conn.close()
                
    return redirect(url_for('interview_dashboard'))

@app.route('/interview/application/update/<int:app_id>', methods=['POST'])
@login_required
def update_application(app_id):
    new_stage = request.form.get('stage')
    
    if new_stage:
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        UPDATE applications SET stage = %s WHERE id = %s AND user_id = %s
                    """, (new_stage, app_id, session['user_id']))
                    conn.commit()
                update_interview_score(session['user_id'])
            except Exception as e:
                flash('Error updating application.', 'error')
            finally:
                conn.close()
                
    return redirect(url_for('interview_dashboard'))

@app.route('/interview/hr/save/<int:q_id>', methods=['POST'])
@login_required
def save_hr_progress(q_id):
    # This route will receive JSON from a fetch request
    data = request.get_json()
    notes = data.get('notes', '')
    is_prepared = data.get('is_prepared', False)
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO user_hr_progress (user_id, question_id, is_prepared, notes)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE is_prepared = VALUES(is_prepared), notes = VALUES(notes)
                """, (session['user_id'], q_id, is_prepared, notes))
                conn.commit()
                return jsonify({'status': 'success'})
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)})
        finally:
            conn.close()
            
    return jsonify({'status': 'error', 'message': 'Database connection failed'})

@app.route('/prep')
@login_required
def interview_prep_dashboard():
    subjects = [
        'C', 'C++', 'Java', 'Python', 
        'DBMS', 'Operating Systems', 'Computer Networks', 'OOP'
    ]
    return render_template('prep.html', subjects=subjects)

@app.route('/prep/<subject>')
@login_required
def interview_prep_subject(subject):
    conn = get_db_connection()
    questions = []
    bookmarked_ids = []
    
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM interview_questions WHERE subject = %s", (subject,))
                questions = cursor.fetchall()
                
                cursor.execute("SELECT question_id FROM user_bookmarks WHERE user_id = %s", (session['user_id'],))
                bookmarks = cursor.fetchall()
                bookmarked_ids = [b['question_id'] for b in bookmarks]
        finally:
            conn.close()
            
    return render_template('prep_questions.html', subject=subject, questions=questions, bookmarked_ids=bookmarked_ids)

@app.route('/prep/bookmark/<int:question_id>', methods=['POST'])
@login_required
def toggle_bookmark(question_id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Check if bookmark exists
                cursor.execute("SELECT id FROM user_bookmarks WHERE user_id = %s AND question_id = %s", (session['user_id'], question_id))
                bookmark = cursor.fetchone()
                
                if bookmark:
                    # Remove it
                    cursor.execute("DELETE FROM user_bookmarks WHERE id = %s", (bookmark['id'],))
                    status = 'removed'
                else:
                    # Add it
                    cursor.execute("INSERT INTO user_bookmarks (user_id, question_id) VALUES (%s, %s)", (session['user_id'], question_id))
                    status = 'added'
                
            conn.commit()
            return jsonify({'status': 'success', 'action': status})
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)}), 500
        finally:
            conn.close()
            
    return jsonify({'status': 'error', 'message': 'Database connection failed'}), 500

@app.route('/hr_prep')
@login_required
def hr_prep_dashboard():
    conn = get_db_connection()
    questions = []
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM hr_questions")
                questions = cursor.fetchall()
        finally:
            conn.close()
    return render_template('hr_prep.html', questions=questions)

def generate_roadmap(company, days_available, skill_level):
    company = company.lower()
    product_based = ['google', 'amazon', 'microsoft', 'facebook', 'meta', 'apple', 'netflix', 'adobe', 'uber']
    is_product_based = any(c in company for c in product_based)
    
    if is_product_based:
        alloc = [0.1, 0.6, 0.2, 0.1]
    else:
        alloc = [0.4, 0.3, 0.2, 0.1]
        
    days = int(days_available)
    aptitude_days = max(1, int(days * alloc[0]))
    coding_days = max(1, int(days * alloc[1]))
    core_days = max(1, int(days * alloc[2]))
    mock_days = max(1, days - (aptitude_days + coding_days + core_days))
    
    roadmap = []
    current_day = 1
    
    aptitude_topics = ["Quants - Numbers & Percentages", "Logical Reasoning", "Data Interpretation", "Time & Work, Speed & Distance"]
    coding_topics = ["Arrays & Strings", "Hashing & Two Pointers", "Linked Lists & Stacks", "Trees & Graphs", "Dynamic Programming"]
    if skill_level == 'Advanced':
        coding_topics = ["Trees & Graphs", "Dynamic Programming", "System Design", "Advanced Graph Algorithms", "Segment Trees"]
    elif skill_level == 'Beginner':
        coding_topics = ["Basic Math & Logic", "Arrays & Strings", "Sorting & Searching", "Hashing", "Linked Lists"]
        
    core_topics = ["DBMS - SQL & Normalization", "OS - Threads & Deadlocks", "Computer Networks - OSI & TCP/IP", "OOP Concepts"]
    
    for i in range(aptitude_days):
        roadmap.append({"day": current_day, "category": "Aptitude", "topic": aptitude_topics[i % len(aptitude_topics)]})
        current_day += 1
    for i in range(coding_days):
        roadmap.append({"day": current_day, "category": "Coding", "topic": coding_topics[i % len(coding_topics)]})
        current_day += 1
    for i in range(core_days):
        roadmap.append({"day": current_day, "category": "Core CS", "topic": core_topics[i % len(core_topics)]})
        current_day += 1
    for i in range(mock_days):
        roadmap.append({"day": current_day, "category": "HR & Mock", "topic": "Mock Interview & Resume Revision"})
        current_day += 1
        
    return roadmap

@app.route('/roadmap')
@login_required
def roadmap_dashboard():
    conn = get_db_connection()
    roadmaps = []
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM user_roadmaps WHERE user_id = %s ORDER BY created_at DESC", (session['user_id'],))
                roadmaps = cursor.fetchall()
        finally:
            conn.close()
    return render_template('roadmap.html', roadmaps=roadmaps)

@app.route('/roadmap/generate', methods=['POST'])
@login_required
def roadmap_generate():
    company = request.form.get('company_name', 'Tech Company')
    days = int(request.form.get('days_available', 30))
    level = request.form.get('skill_level', 'Intermediate')
    
    roadmap_data = generate_roadmap(company, days, level)
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO user_roadmaps (user_id, company_name, days_available, skill_level, roadmap_data)
                    VALUES (%s, %s, %s, %s, %s)
                """, (session['user_id'], company, days, level, json.dumps(roadmap_data)))
                roadmap_id = cursor.lastrowid
            conn.commit()
            return redirect(url_for('roadmap_view', roadmap_id=roadmap_id))
        finally:
            conn.close()
            
    flash('Database error', 'error')
    return redirect(url_for('roadmap_dashboard'))

@app.route('/roadmap/view/<int:roadmap_id>')
@login_required
def roadmap_view(roadmap_id):
    conn = get_db_connection()
    roadmap = None
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM user_roadmaps WHERE id = %s AND user_id = %s", (roadmap_id, session['user_id']))
                row = cursor.fetchone()
                if row:
                    roadmap = {
                        'company_name': row['company_name'],
                        'days_available': row['days_available'],
                        'skill_level': row['skill_level'],
                        'data': json.loads(row['roadmap_data'])
                    }
        finally:
            conn.close()
            
    if not roadmap:
        flash('Roadmap not found', 'error')
        return redirect(url_for('roadmap_dashboard'))
        
    return render_template('roadmap_view.html', roadmap=roadmap)

@app.route('/mock_test')
@login_required
def mock_test_dashboard():
    conn = get_db_connection()
    past_results = []
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM test_results WHERE user_id = %s ORDER BY created_at DESC", (session['user_id'],))
                past_results = cursor.fetchall()
        finally:
            conn.close()
    return render_template('mock_test.html', past_results=past_results)

@app.route('/mock_test/start')
@login_required
def mock_test_start():
    conn = get_db_connection()
    questions = []
    if conn:
        try:
            with conn.cursor() as cursor:
                # Select 10 random questions
                cursor.execute("SELECT id, category, question_text, option_a, option_b, option_c, option_d, correct_option FROM aptitude_questions ORDER BY RAND() LIMIT 10")
                questions = cursor.fetchall()
                
                # Store secure answer key in session
                answer_key = {str(q['id']): {'correct': q['correct_option'], 'category': q['category']} for q in questions}
                session['mock_test_key'] = answer_key
        finally:
            conn.close()
            
    if not questions:
        flash("No questions available in the database.", "error")
        return redirect(url_for('mock_test_dashboard'))
        
    return render_template('mock_test_quiz.html', questions=questions)

@app.route('/mock_test/submit', methods=['POST'])
@login_required
def mock_test_submit():
    if 'mock_test_key' not in session:
        flash('Test session expired.', 'error')
        return redirect(url_for('mock_test_dashboard'))
        
    answer_key = session.pop('mock_test_key')
    total_questions = len(answer_key)
    score = 0
    category_stats = {}
    
    # Initialize category stats
    for v in answer_key.values():
        cat = v['category']
        if cat not in category_stats:
            category_stats[cat] = {'total': 0, 'correct': 0}
        category_stats[cat]['total'] += 1
        
    # Calculate score and update category stats
    for q_id, correct_data in answer_key.items():
        user_answer = request.form.get(f'q_{q_id}')
        if user_answer and user_answer == correct_data['correct']:
            score += 1
            category_stats[correct_data['category']]['correct'] += 1
            
    percentage = (score / total_questions) * 100 if total_questions > 0 else 0
    
    # Save to database
    conn = get_db_connection()
    result_id = None
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO test_results (user_id, score, total_questions, percentage, analysis_data)
                    VALUES (%s, %s, %s, %s, %s)
                """, (session['user_id'], score, total_questions, percentage, json.dumps(category_stats)))
                result_id = cursor.lastrowid
            conn.commit()
            
            # Update daily streak since they completed a test
            update_daily_streak(session['user_id'])
        finally:
            conn.close()
            
    if result_id:
        return redirect(url_for('mock_test_result', result_id=result_id))
    else:
        flash('Failed to save results.', 'error')
        return redirect(url_for('mock_test_dashboard'))

@app.route('/mock_test/result/<int:result_id>')
@login_required
def mock_test_result(result_id):
    conn = get_db_connection()
    result_data = None
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM test_results WHERE id = %s AND user_id = %s", (result_id, session['user_id']))
                row = cursor.fetchone()
                if row:
                    result_data = row
                    result_data['analysis'] = json.loads(row['analysis_data'])
        finally:
            conn.close()
            
    if not result_data:
        flash('Result not found.', 'error')
        return redirect(url_for('mock_test_dashboard'))
        
    return render_template('mock_test_result.html', result=result_data)

@app.route('/progress')
@login_required
def progress_dashboard():
    conn = get_db_connection()
    stats = {
        'tests_completed': 0,
        'coding_solved': 0,
        'questions_read': 0,
        'study_hours': 0.0
    }
    recent_tests = []
    
    if conn:
        try:
            with conn.cursor() as cursor:
                user_id = session['user_id']
                
                # 1. Tests Completed
                cursor.execute("SELECT COUNT(*) as c FROM test_results WHERE user_id = %s", (user_id,))
                stats['tests_completed'] = cursor.fetchone()['c']
                
                # 2. Coding Problems Solved
                cursor.execute("SELECT COUNT(*) as c FROM user_coding_progress WHERE user_id = %s", (user_id,))
                stats['coding_solved'] = cursor.fetchone()['c']
                
                # 3. Questions Read (Bookmarks + Prepared HR)
                cursor.execute("SELECT COUNT(*) as c FROM user_bookmarks WHERE user_id = %s", (user_id,))
                tech_read = cursor.fetchone()['c']
                
                cursor.execute("SELECT COUNT(*) as c FROM user_hr_progress WHERE user_id = %s AND is_prepared = TRUE", (user_id,))
                hr_read = cursor.fetchone()['c']
                
                stats['questions_read'] = tech_read + hr_read
                
                # 4. Calculate Study Hours
                hours = (stats['coding_solved'] * 1.0) + (stats['tests_completed'] * 0.5) + (stats['questions_read'] * 0.2)
                stats['study_hours'] = round(hours, 1)
                
                # 5. Fetch last 5 mock tests for bar chart
                cursor.execute("SELECT percentage, created_at FROM test_results WHERE user_id = %s ORDER BY created_at DESC LIMIT 5", (user_id,))
                tests = cursor.fetchall()
                # Reverse to make it chronological (left to right)
                recent_tests = list(reversed(tests))
        finally:
            conn.close()
            
    # Format data for Chart.js
    test_labels = [t['created_at'].strftime('%b %d') for t in recent_tests]
    test_scores = [float(t['percentage']) for t in recent_tests]
    
    return render_template('progress.html', stats=stats, test_labels=test_labels, test_scores=test_scores)

# ==========================================
# ADMIN PANEL ROUTES
# ==========================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute('SELECT * FROM admins WHERE username = %s', (username,))
                    admin = cursor.fetchone()
                    if admin and check_password_hash(admin['password'], password):
                        session.clear() # Clear user session
                        session['admin_id'] = admin['id']
                        session['admin_username'] = admin['username']
                        return redirect(url_for('admin_dashboard'))
                    else:
                        flash('Invalid credentials', 'error')
            finally:
                conn.close()
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    stats = {}
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT COUNT(*) as c FROM users')
                stats['users'] = cursor.fetchone()['c']
                cursor.execute('SELECT COUNT(*) as c FROM aptitude_questions')
                stats['aptitude'] = cursor.fetchone()['c']
                cursor.execute('SELECT COUNT(*) as c FROM coding_questions')
                stats['coding'] = cursor.fetchone()['c']
                cursor.execute('SELECT COUNT(*) as c FROM interview_questions')
                stats['interview'] = cursor.fetchone()['c']
                cursor.execute('SELECT COUNT(*) as c FROM test_results')
                stats['tests_taken'] = cursor.fetchone()['c']
        finally:
            conn.close()
    return render_template('admin_dashboard.html', stats=stats)

# --- USERS CRUD ---
@app.route('/admin/users')
@admin_required
def admin_users():
    users = []
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT id, name, email, college, branch, created_at FROM users ORDER BY created_at DESC')
                users = cursor.fetchall()
        finally:
            conn.close()
    return render_template('admin_users.html', users=users)

@app.route('/admin/users/delete/<int:id>', methods=['POST'])
@admin_required
def delete_user(id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('DELETE FROM users WHERE id = %s', (id,))
            conn.commit()
            flash('User deleted successfully', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_users'))

# --- APTITUDE CRUD ---
@app.route('/admin/aptitude')
@admin_required
def admin_aptitude():
    questions = []
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM aptitude_questions ORDER BY id DESC')
                questions = cursor.fetchall()
        finally:
            conn.close()
    return render_template('admin_aptitude.html', questions=questions)

@app.route('/admin/aptitude/add', methods=['POST'])
@admin_required
def add_aptitude():
    category = request.form['category']
    question = request.form['question_text']
    opt_a = request.form['option_a']
    opt_b = request.form['option_b']
    opt_c = request.form['option_c']
    opt_d = request.form['option_d']
    correct = request.form['correct_answer']
    explanation = request.form['explanation']
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('''INSERT INTO aptitude_questions 
                    (category, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''', 
                    (category, question, opt_a, opt_b, opt_c, opt_d, correct, explanation))
            conn.commit()
            flash('Question added', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_aptitude'))

@app.route('/admin/aptitude/delete/<int:id>', methods=['POST'])
@admin_required
def delete_aptitude(id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('DELETE FROM aptitude_questions WHERE id = %s', (id,))
            conn.commit()
            flash('Question deleted', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_aptitude'))

# --- CODING CRUD ---
@app.route('/admin/coding')
@admin_required
def admin_coding():
    questions = []
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM coding_questions ORDER BY id DESC')
                questions = cursor.fetchall()
        finally:
            conn.close()
    return render_template('admin_coding.html', questions=questions)

@app.route('/admin/coding/add', methods=['POST'])
@admin_required
def add_coding():
    topic = request.form['topic']
    title = request.form['title']
    difficulty = request.form['difficulty']
    statement = request.form['problem_statement']
    sample_in = request.form['sample_input']
    sample_out = request.form['sample_output']
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('''INSERT INTO coding_questions 
                    (topic, title, difficulty, problem_statement, sample_input, sample_output) 
                    VALUES (%s, %s, %s, %s, %s, %s)''', 
                    (topic, title, difficulty, statement, sample_in, sample_out))
            conn.commit()
            flash('Coding problem added', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_coding'))

@app.route('/admin/coding/delete/<int:id>', methods=['POST'])
@admin_required
def delete_coding(id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('DELETE FROM coding_questions WHERE id = %s', (id,))
            conn.commit()
            flash('Coding problem deleted', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_coding'))

# --- INTERVIEW CRUD ---
@app.route('/admin/interview')
@admin_required
def admin_interview():
    questions = []
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM interview_questions ORDER BY id DESC')
                questions = cursor.fetchall()
        finally:
            conn.close()
    return render_template('admin_interview.html', questions=questions)

@app.route('/admin/interview/add', methods=['POST'])
@admin_required
def add_interview():
    subject = request.form['subject']
    question = request.form['question']
    answer = request.form['answer']
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('''INSERT INTO interview_questions 
                    (subject, question, answer) VALUES (%s, %s, %s)''', 
                    (subject, question, answer))
            conn.commit()
            flash('Interview question added', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_interview'))

@app.route('/admin/interview/delete/<int:id>', methods=['POST'])
@admin_required
def delete_interview(id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('DELETE FROM interview_questions WHERE id = %s', (id,))
            conn.commit()
            flash('Interview question deleted', 'success')
        finally:
            conn.close()
    return redirect(url_for('admin_interview'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
