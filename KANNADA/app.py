# app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
import google.generativeai as genai
from googletrans import Translator
import json
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['DATABASE'] = 'users.db'

# Configure Gemini AI
genai.configure(api_key='AIzaSyDUtcgpid7ZNx_O4HV6zR4PC1WTVYYzxAE')
gemini_model = genai.GenerativeModel('gemini-2.0-flash')
chat = gemini_model.start_chat(history=[])

translator = Translator()

# Database functions
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        ''')
        db.commit()

def close_db(e=None):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.teardown_appcontext
def teardown_db(e=None):
    close_db()

# Auth routes
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        db = get_db()
        error = None
        
        if not username:
            error = 'Username is required'
        elif not password:
            error = 'Password is required'
        elif not email:
            error = 'Email is required'
        
        if error is None:
            try:
                db.execute(
                    "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), email)
                )
                db.commit()
                flash('Account created successfully! Please login.', 'success')
                return redirect(url_for('login'))
            except db.IntegrityError:
                error = f"User {username} or email {email} is already registered."
        
        flash(error, 'error')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        error = None
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        
        if user is None:
            error = 'Incorrect username'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password'
        
        if error is None:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        
        flash(error, 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# Main app routes
@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        text = request.form.get('text', '')
        if not text:
            flash('Please enter a sentence', 'error')
            return render_template('index.html', username=session['username'])
        
        try:
            translation = translator.translate(text, dest='kn').text
            analysis = analyze_kannada(translation)
            
            if 'error' in analysis:
                flash(analysis['error'], 'error')
                return render_template('index.html', username=session['username'])
            
            return render_template('results.html',
                                username=session['username'],
                                original=text,
                                kannada=translation,
                                words=analysis.get('words', []),
                                sandhi=analysis.get('sandhi', []),
                                samasa=analysis.get('samasa', []))
        except Exception as e:
            flash(str(e), 'error')
            return render_template('index.html', username=session['username'])
    
    return render_template('index.html', username=session['username'])

def analyze_kannada(text):
    prompt = f"""
    Analyze this Kannada sentence and provide:
    1. POS tagging for each word (only word, root and POS tag)
    2. All Sandhi splits with components
    3. All Samasa compounds with classification

    Use standard Universal POS tags: NOUN, VERB, ADJ, ADV, PRON, ADP, CONJ, INTJ, PART, DET, NUM, PUNCT

    Return ONLY in this exact JSON format:
    {{
        "words": [
            {{
                "word": "ಪದ",
                "root": "ಮೂಲ",
                "pos": "STANDARD_POS_TAG"
            }}
        ],
        "sandhi": [
            {{
                "type": "ಸಂಧಿ_ಪ್ರಕಾರ",
                "components": ["ಭಾಗ1", "ಭಾಗ2"],
                "result": "ಪರಿಣಾಮ"
            }}
        ],
        "samasa": [
            {{
                "type": "ಸಮಾಸ_ಪ್ರಕಾರ",
                "components": ["ಭಾಗ1", "ಭಾಗ2"],
                "meaning": "ಅರ್ಥ"
            }}
        ]
    }}
    
    Analyze this sentence: {text}
    """
    try:
        response = chat.send_message(prompt)
        json_str = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(json_str)
    except Exception as e:
        return {"error": str(e)}

if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE']):
        init_db()
    app.run(debug=True)
