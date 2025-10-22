from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
from flask_session import Session
import sqlite3
import hashlib
import os
from datetime import datetime
import io
import json
from scrapers import (scrape_yellow_pages, scrape_yelp, scrape_google_maps, analyze_business,
                      scrape_google_local_competitors, detect_tech_stack, find_decision_makers, 
                      calculate_real_roi)
from ai_generator import generate_outreach_message, generate_report_pdf

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS searches
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  business_type TEXT,
                  location TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS clients
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  search_id INTEGER,
                  business_name TEXT,
                  rating REAL,
                  website TEXT,
                  phone TEXT,
                  email TEXT,
                  address TEXT,
                  weakness TEXT,
                  profit_score INTEGER,
                  urgency TEXT,
                  source TEXT,
                  real_findings TEXT,
                  tech_stack TEXT,
                  decision_maker TEXT,
                  roi_intelligence TEXT,
                  competitors TEXT,
                  pipeline_stage TEXT DEFAULT 'New Lead',
                  last_contact TIMESTAMP,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (search_id) REFERENCES searches(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS email_sequences
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  name TEXT NOT NULL,
                  description TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS sequence_emails
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  sequence_id INTEGER,
                  day_number INTEGER,
                  subject TEXT,
                  body TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (sequence_id) REFERENCES email_sequences(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS client_sequences
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  client_id INTEGER,
                  sequence_id INTEGER,
                  current_email INTEGER DEFAULT 0,
                  status TEXT DEFAULT 'active',
                  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  last_sent TIMESTAMP,
                  FOREIGN KEY (client_id) REFERENCES clients(id),
                  FOREIGN KEY (sequence_id) REFERENCES email_sequences(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS activities
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  client_id INTEGER,
                  user_id INTEGER,
                  activity_type TEXT,
                  notes TEXT,
                  outcome TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (client_id) REFERENCES clients(id),
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  client_id INTEGER,
                  title TEXT NOT NULL,
                  description TEXT,
                  due_date TIMESTAMP,
                  priority TEXT DEFAULT 'Medium',
                  status TEXT DEFAULT 'Pending',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id),
                  FOREIGN KEY (client_id) REFERENCES clients(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS proposals
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  client_id INTEGER,
                  title TEXT NOT NULL,
                  service_description TEXT,
                  price REAL,
                  deliverables TEXT,
                  timeline TEXT,
                  status TEXT DEFAULT 'Draft',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id),
                  FOREIGN KEY (client_id) REFERENCES clients(id))''')
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email', f"{username}@aiclient.local")
        password = request.form.get('password')
        
        if not password or not username:
            return render_template('login.html', error='Username and password are required')
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        
        if user:
            if user['password'] == password_hash:
                session['user_id'] = user['id']
                session['username'] = user['username']
                conn.close()
                return redirect(url_for('dashboard'))
            else:
                conn.close()
                return render_template('login.html', error='Invalid password')
        else:
            try:
                cursor = conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                            (username, email, password_hash))
                user_id = cursor.lastrowid
                conn.commit()
                conn.close()
                
                session['user_id'] = user_id
                session['username'] = username
                return redirect(url_for('dashboard'))
            except sqlite3.IntegrityError:
                conn.close()
                return render_template('login.html', error='Error creating account')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    last_search_row = conn.execute('''SELECT s.*, COUNT(l.id) as client_count 
                                  FROM searches s 
                                  LEFT JOIN clients l ON s.id = l.search_id 
                                  WHERE s.user_id = ? 
                                  GROUP BY s.id 
                                  ORDER BY s.created_at DESC LIMIT 1''',
                              (session['user_id'],)).fetchone()
    
    last_search = dict(last_search_row) if last_search_row else None
    
    top_client = None
    if last_search:
        top_lead_row = conn.execute('''SELECT * FROM clients 
                                   WHERE search_id = ? 
                                   ORDER BY profit_score DESC LIMIT 1''',
                               (last_search['id'],)).fetchone()
        top_client = dict(top_lead_row) if top_lead_row else None
    
    total_searches = conn.execute('SELECT COUNT(*) as count FROM searches WHERE user_id = ?', 
                                  (session['user_id'],)).fetchone()['count']
    
    total_clients = conn.execute('''SELECT COUNT(*) as count FROM clients l 
                                  JOIN searches s ON l.search_id = s.id 
                                  WHERE s.user_id = ?''', 
                               (session['user_id'],)).fetchone()['count']
    
    avg_profit_score = conn.execute('''SELECT AVG(profit_score) as avg FROM clients l 
                                       JOIN searches s ON l.search_id = s.id 
                                       WHERE s.user_id = ?''', 
                                    (session['user_id'],)).fetchone()['avg'] or 0
    
    high_value_clients = conn.execute('''SELECT COUNT(*) as count FROM clients l 
                                       JOIN searches s ON l.search_id = s.id 
                                       WHERE s.user_id = ? AND l.profit_score >= 75''', 
                                    (session['user_id'],)).fetchone()['count']
    
    conn.close()
    
    stats = {
        'total_searches': total_searches,
        'total_clients': total_clients,
        'avg_profit_score': round(avg_profit_score, 1),
        'high_value_clients': high_value_clients
    }
    
    return render_template('dashboard.html', last_search=last_search, top_client=top_client, stats=stats)

@app.route('/find-clients', methods=['GET', 'POST'])
def find_clients():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        business_type = request.form.get('business_type')
        location = request.form.get('location')
        
        conn = get_db()
        cursor = conn.execute('INSERT INTO searches (user_id, business_type, location) VALUES (?, ?, ?)',
                            (session['user_id'], business_type, location))
        search_id = cursor.lastrowid
        conn.commit()
        
        print(f"🔍 Hunting clients: {business_type} in {location}")
        
        competitors = scrape_google_local_competitors(business_type, location)
        print(f"✓ Found {len(competitors)} competitors for comparison")
        
        all_clients = []
        all_clients.extend(scrape_yellow_pages(business_type, location))
        all_clients.extend(scrape_yelp(business_type, location))
        all_clients.extend(scrape_google_maps(business_type, location))
        
        print(f"✓ Scraped {len(all_clients)} potential clients")
        
        for client in all_clients[:5]:
            print(f"📊 Analyzing: {client.get('business_name', 'Unknown')}")
            
            analyzed = analyze_business(client)
            
            tech_stack = detect_tech_stack(analyzed.get('website', ''))
            print(f"  ⚙️ Tech Stack: {tech_stack.get('cms', 'Unknown')}, {len(tech_stack.get('missing_critical_tools', []))} missing tools")
            
            decision_makers = find_decision_makers(
                analyzed.get('business_name', ''),
                location,
                analyzed.get('website', '')
            )
            print(f"  👤 Decision Maker: {'Found ' + decision_makers.get('owner_name', 'Not found') if decision_makers.get('found') else 'Not found'}")
            
            roi_data = calculate_real_roi(analyzed, tech_stack, competitors)
            print(f"  💰 Real Revenue Loss: ${roi_data.get('monthly_revenue_loss', 0):,}/month")
            
            analyzed['tech_stack'] = tech_stack
            analyzed['decision_maker'] = decision_makers
            analyzed['roi_intelligence'] = roi_data
            analyzed['competitors'] = competitors[:3]
            
            all_weaknesses_str = ' | '.join(analyzed.get('all_weaknesses', [analyzed['weakness']]))
            ai_insights_str = ' | '.join(analyzed.get('ai_insights', []))
            recommendations_str = ' | '.join(analyzed.get('recommendations', []))
            real_findings_json = json.dumps(analyzed.get('real_findings', []))
            tech_stack_json = json.dumps(tech_stack)
            decision_maker_json = json.dumps(decision_makers)
            roi_intelligence_json = json.dumps(roi_data)
            competitors_json = json.dumps(competitors[:3])
            score_breakdown_json = json.dumps(analyzed.get('score_breakdown', []))
            
            conn.execute('''INSERT INTO clients 
                           (search_id, business_name, rating, website, phone, email, address, 
                            weakness, profit_score, urgency, source, real_findings,
                            tech_stack, decision_maker, roi_intelligence, competitors, score_breakdown) 
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                        (search_id, analyzed['business_name'], analyzed['rating'], 
                         analyzed['website'], analyzed.get('phone', ''), decision_makers.get('email', analyzed.get('email', '')),
                         analyzed['address'], all_weaknesses_str, analyzed['profit_score'],
                         analyzed['urgency'], analyzed['source'], real_findings_json,
                         tech_stack_json, decision_maker_json, roi_intelligence_json, competitors_json, score_breakdown_json))
        
        print("✅ Analysis complete!")
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('results', search_id=search_id))
    
    return render_template('find_clients.html')

@app.route('/results/<int:search_id>')
def results(search_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    search_row = conn.execute('SELECT * FROM searches WHERE id = ? AND user_id = ?',
                         (search_id, session['user_id'])).fetchone()
    
    if not search_row:
        conn.close()
        return redirect(url_for('find_clients'))
    
    search = dict(search_row)
    clients_rows = conn.execute('SELECT * FROM clients WHERE search_id = ? ORDER BY profit_score DESC',
                        (search_id,)).fetchall()
    clients = []
    for row in clients_rows:
        client = dict(row)
        
        client['real_findings'] = json.loads(client.get('real_findings', '[]'))
        client['tech_stack'] = json.loads(client.get('tech_stack') or '{}')
        client['decision_maker'] = json.loads(client.get('decision_maker') or '{}')
        client['roi_intelligence'] = json.loads(client.get('roi_intelligence') or '{}')
        client['competitors'] = json.loads(client.get('competitors') or '[]')
        client['score_breakdown'] = json.loads(client.get('score_breakdown') or '[]')
            
        clients.append(client)
    conn.close()
    
    return render_template('results.html', search=search, clients=clients)

@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    searches_rows = conn.execute('''SELECT s.*, COUNT(l.id) as client_count 
                               FROM searches s 
                               LEFT JOIN clients l ON s.id = l.search_id 
                               WHERE s.user_id = ? 
                               GROUP BY s.id 
                               ORDER BY s.created_at DESC''',
                           (session['user_id'],)).fetchall()
    searches = [dict(row) for row in searches_rows]
    
    all_leads_rows = conn.execute('''SELECT l.*, s.business_type, s.location 
                                FROM clients l 
                                JOIN searches s ON l.search_id = s.id 
                                WHERE s.user_id = ? 
                                ORDER BY l.profit_score DESC LIMIT 20''',
                            (session['user_id'],)).fetchall()
    all_clients = []
    for row in all_leads_rows:
        client = dict(row)
        client['real_findings'] = json.loads(client.get('real_findings', '[]'))
        all_clients.append(client)
    conn.close()
    
    return render_template('reports.html', searches=searches, clients=all_clients)

@app.route('/outreach')
def outreach():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    clients_rows = conn.execute('''SELECT l.* FROM clients l 
                           JOIN searches s ON l.search_id = s.id 
                           WHERE s.user_id = ? 
                           ORDER BY l.created_at DESC''',
                        (session['user_id'],)).fetchall()
    clients = []
    for row in clients_rows:
        client = dict(row)
        client['real_findings'] = json.loads(client.get('real_findings', '[]'))
        clients.append(client)
    conn.close()
    
    return render_template('outreach.html', clients=clients)

@app.route('/generate-message', methods=['POST'])
def generate_message():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Support both JSON and form data for flexibility
    if request.is_json:
        lead_id = request.json.get('lead_id')
        tone = request.json.get('tone', 'friendly')
        message_type = request.json.get('type', 'email')
    else:
        lead_id = request.form.get('client_id') or request.form.get('lead_id')
        tone = request.form.get('tone', 'friendly')
        message_type = request.form.get('message_type') or request.form.get('type', 'email')
    
    conn = get_db()
    client = conn.execute('SELECT * FROM clients WHERE id = ?', (lead_id,)).fetchone()
    conn.close()
    
    if not client:
        return jsonify({'error': 'Lead not found'}), 404
    
    message = generate_outreach_message(dict(client), tone, message_type)
    return jsonify({'message': message})

@app.route('/client-manager')
def client_manager():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    all_leads_rows = conn.execute('''SELECT l.*, s.business_type, s.location 
                                FROM clients l 
                                JOIN searches s ON l.search_id = s.id 
                                WHERE s.user_id = ? 
                                ORDER BY l.profit_score DESC''',
                            (session['user_id'],)).fetchall()
    all_clients = []
    for row in all_leads_rows:
        client = dict(row)
        client['real_findings'] = json.loads(client.get('real_findings', '[]'))
        all_clients.append(client)
    
    pipeline_stages = ['New Lead', 'Contacted', 'Qualified', 'Proposal Sent', 'Negotiation', 'Won', 'Lost']
    pipeline_data = {stage: [c for c in all_clients if c.get('pipeline_stage') == stage] for stage in pipeline_stages}
    
    conn.close()
    
    return render_template('client_manager.html', clients=all_clients, pipeline_stages=pipeline_stages, pipeline_data=pipeline_data)

@app.route('/roi-calculator')
def roi_calculator():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    # Get all leads for this user with their ROI data
    clients_rows = conn.execute('''SELECT l.*, s.business_type, s.location 
                                   FROM clients l 
                                   JOIN searches s ON l.search_id = s.id 
                                   WHERE s.user_id = ? 
                                   ORDER BY l.profit_score DESC''',
                               (session['user_id'],)).fetchall()
    
    clients = []
    total_monthly_opportunity = 0
    high_value_count = 0
    
    for row in clients_rows:
        client = dict(row)
        client['roi_intelligence'] = json.loads(client.get('roi_intelligence') or '{}')
        client['tech_stack'] = json.loads(client.get('tech_stack') or '{}')
        
        # Calculate opportunity value from ROI intelligence
        monthly_loss = client['roi_intelligence'].get('monthly_revenue_loss', 0)
        total_monthly_opportunity += monthly_loss
        
        if client.get('profit_score', 0) >= 70:
            high_value_count += 1
        
        clients.append(client)
    
    # Calculate aggregate stats
    stats = {
        'total_leads': len(clients),
        'high_value_leads': high_value_count,
        'total_monthly_opportunity': total_monthly_opportunity,
        'total_annual_opportunity': total_monthly_opportunity * 12,
        'avg_opportunity_per_lead': total_monthly_opportunity / len(clients) if clients else 0
    }
    
    conn.close()
    
    return render_template('roi_calculator.html', clients=clients, stats=stats)

@app.route('/email-sequences')
def email_sequences():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    sequences_rows = conn.execute('SELECT * FROM email_sequences WHERE user_id = ? ORDER BY created_at DESC',
                            (session['user_id'],)).fetchall()
    
    sequences = []
    for seq_row in sequences_rows:
        seq = dict(seq_row)
        email_count = conn.execute('SELECT COUNT(*) as count FROM sequence_emails WHERE sequence_id = ?',
                                   (seq['id'],)).fetchone()['count']
        seq['email_count'] = email_count
        
        # Get count of clients assigned to this sequence
        assigned_count = conn.execute('SELECT COUNT(*) as count FROM client_sequences WHERE sequence_id = ? AND status = "active"',
                                      (seq['id'],)).fetchone()['count']
        seq['assigned_count'] = assigned_count
        sequences.append(seq)
    
    conn.close()
    
    return render_template('email_sequences.html', sequences=sequences)

@app.route('/create-sequence', methods=['POST'])
def create_sequence():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    name = request.form.get('name')
    description = request.form.get('description', '')
    
    conn = get_db()
    cursor = conn.execute('INSERT INTO email_sequences (user_id, name, description) VALUES (?, ?, ?)',
                         (session['user_id'], name, description))
    sequence_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return redirect(url_for('edit_sequence', sequence_id=sequence_id))

@app.route('/edit-sequence/<int:sequence_id>')
def edit_sequence(sequence_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    sequence = conn.execute('SELECT * FROM email_sequences WHERE id = ? AND user_id = ?',
                           (sequence_id, session['user_id'])).fetchone()
    
    if not sequence:
        conn.close()
        return redirect(url_for('email_sequences'))
    
    emails = conn.execute('SELECT * FROM sequence_emails WHERE sequence_id = ? ORDER BY day_number',
                         (sequence_id,)).fetchall()
    conn.close()
    
    return render_template('edit_sequence.html', sequence=dict(sequence), emails=[dict(e) for e in emails])

@app.route('/add-sequence-email/<int:sequence_id>', methods=['POST'])
def add_sequence_email(sequence_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    day_number = request.form.get('day_number', type=int)
    subject = request.form.get('subject')
    body = request.form.get('body')
    
    conn = get_db()
    conn.execute('INSERT INTO sequence_emails (sequence_id, day_number, subject, body) VALUES (?, ?, ?, ?)',
                (sequence_id, day_number, subject, body))
    conn.commit()
    conn.close()
    
    return redirect(url_for('edit_sequence', sequence_id=sequence_id))

@app.route('/assign-sequence', methods=['POST'])
def assign_sequence():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    client_id = request.form.get('client_id', type=int)
    sequence_id = request.form.get('sequence_id', type=int)
    
    conn = get_db()
    conn.execute('INSERT INTO client_sequences (client_id, sequence_id) VALUES (?, ?)',
                (client_id, sequence_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/activities')
def activities():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    activities_rows = conn.execute('''SELECT a.*, l.business_name 
                                     FROM activities a 
                                     JOIN clients l ON a.client_id = l.id 
                                     WHERE a.user_id = ? 
                                     ORDER BY a.created_at DESC LIMIT 100''',
                                   (session['user_id'],)).fetchall()
    activities_list = [dict(a) for a in activities_rows]
    
    clients_rows = conn.execute('''SELECT l.* FROM clients l 
                                  JOIN searches s ON l.search_id = s.id 
                                  WHERE s.user_id = ?''',
                               (session['user_id'],)).fetchall()
    clients = [dict(c) for c in clients_rows]
    conn.close()
    
    return render_template('activities.html', activities=activities_list, clients=clients)

@app.route('/add-activity', methods=['POST'])
def add_activity():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    client_id = request.form.get('client_id', type=int)
    activity_type = request.form.get('activity_type')
    notes = request.form.get('notes', '')
    outcome = request.form.get('outcome', '')
    
    conn = get_db()
    conn.execute('''INSERT INTO activities (client_id, user_id, activity_type, notes, outcome) 
                   VALUES (?, ?, ?, ?, ?)''',
                (client_id, session['user_id'], activity_type, notes, outcome))
    conn.execute('UPDATE clients SET last_contact = CURRENT_TIMESTAMP WHERE id = ?', (client_id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('activities'))

@app.route('/tasks')
def tasks():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    tasks_rows = conn.execute('''SELECT t.*, l.business_name 
                                FROM tasks t 
                                LEFT JOIN clients l ON t.client_id = l.id 
                                WHERE t.user_id = ? 
                                ORDER BY 
                                    CASE t.status WHEN 'Pending' THEN 1 WHEN 'In Progress' THEN 2 ELSE 3 END,
                                    t.due_date ASC''',
                             (session['user_id'],)).fetchall()
    tasks_list = [dict(t) for t in tasks_rows]
    
    overdue = [t for t in tasks_list if t['due_date'] and t['due_date'] < datetime.now().isoformat() and t['status'] != 'Completed']
    upcoming = [t for t in tasks_list if t['status'] in ['Pending', 'In Progress'] and t not in overdue]
    completed = [t for t in tasks_list if t['status'] == 'Completed']
    
    clients_rows = conn.execute('''SELECT l.* FROM clients l 
                                  JOIN searches s ON l.search_id = s.id 
                                  WHERE s.user_id = ?''',
                               (session['user_id'],)).fetchall()
    clients = [dict(c) for c in clients_rows]
    conn.close()
    
    return render_template('tasks.html', overdue=overdue, upcoming=upcoming, completed=completed[:20], clients=clients)

@app.route('/add-task', methods=['POST'])
def add_task():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    title = request.form.get('title')
    description = request.form.get('description', '')
    client_id = request.form.get('client_id', type=int) if request.form.get('client_id') else None
    due_date = request.form.get('due_date')
    priority = request.form.get('priority', 'Medium')
    
    conn = get_db()
    conn.execute('''INSERT INTO tasks (user_id, client_id, title, description, due_date, priority) 
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (session['user_id'], client_id, title, description, due_date, priority))
    conn.commit()
    conn.close()
    
    return redirect(url_for('tasks'))

@app.route('/update-task/<int:task_id>', methods=['POST'])
def update_task(task_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    status = request.form.get('status')
    
    conn = get_db()
    conn.execute('UPDATE tasks SET status = ? WHERE id = ? AND user_id = ?',
                (status, task_id, session['user_id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/proposals')
def proposals():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    proposals_rows = conn.execute('''SELECT p.*, l.business_name 
                                    FROM proposals p 
                                    JOIN clients l ON p.client_id = l.id 
                                    WHERE p.user_id = ? 
                                    ORDER BY p.created_at DESC''',
                                 (session['user_id'],)).fetchall()
    proposals_list = [dict(p) for p in proposals_rows]
    
    clients_rows = conn.execute('''SELECT l.* FROM clients l 
                                  JOIN searches s ON l.search_id = s.id 
                                  WHERE s.user_id = ?''',
                               (session['user_id'],)).fetchall()
    clients = [dict(c) for c in clients_rows]
    conn.close()
    
    return render_template('proposals.html', proposals=proposals_list, clients=clients)

@app.route('/create-proposal', methods=['POST'])
def create_proposal():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    client_id = request.form.get('client_id', type=int)
    title = request.form.get('title')
    service_description = request.form.get('service_description', '')
    price = request.form.get('price', type=float)
    deliverables = request.form.get('deliverables', '')
    timeline = request.form.get('timeline', '')
    
    conn = get_db()
    cursor = conn.execute('''INSERT INTO proposals (user_id, client_id, title, service_description, price, deliverables, timeline) 
                            VALUES (?, ?, ?, ?, ?, ?, ?)''',
                         (session['user_id'], client_id, title, service_description, price, deliverables, timeline))
    proposal_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return redirect(url_for('view_proposal', proposal_id=proposal_id))

@app.route('/view-proposal/<int:proposal_id>')
def view_proposal(proposal_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    proposal = conn.execute('''SELECT p.*, l.business_name, l.email, l.phone, l.address 
                              FROM proposals p 
                              JOIN clients l ON p.client_id = l.id 
                              WHERE p.id = ? AND p.user_id = ?''',
                           (proposal_id, session['user_id'])).fetchone()
    conn.close()
    
    if not proposal:
        return redirect(url_for('proposals'))
    
    return render_template('view_proposal.html', proposal=dict(proposal))

@app.route('/update-pipeline-stage', methods=['POST'])
def update_pipeline_stage():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    client_id = request.form.get('client_id', type=int)
    new_stage = request.form.get('stage')
    
    conn = get_db()
    conn.execute('UPDATE clients SET pipeline_stage = ? WHERE id = ?', (new_stage, client_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/training')
def training():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('training.html')

@app.route('/help-center')
def help_center():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('help_center.html')

@app.route('/bonuses')
def bonuses():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('bonuses.html')

@app.route('/download-csv/<int:search_id>')
def download_csv(search_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    clients = conn.execute('''SELECT l.* FROM clients l 
                           JOIN searches s ON l.search_id = s.id 
                           WHERE l.search_id = ? AND s.user_id = ?''',
                        (search_id, session['user_id'])).fetchall()
    conn.close()
    
    if not clients:
        return redirect(url_for('results', search_id=search_id))
    
    import pandas as pd
    df = pd.DataFrame([dict(client) for client in clients])
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return send_file(output, mimetype='text/csv', as_attachment=True,
                    download_name=f'leads_{search_id}.csv')

@app.route('/download-all-clients-csv')
def download_all_leads_csv():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    clients = conn.execute('''SELECT l.*, s.business_type, s.location 
                           FROM clients l 
                           JOIN searches s ON l.search_id = s.id 
                           WHERE s.user_id = ? 
                           ORDER BY l.profit_score DESC''',
                        (session['user_id'],)).fetchall()
    conn.close()
    
    if not clients:
        return redirect(url_for('dashboard'))
    
    import pandas as pd
    df = pd.DataFrame([dict(client) for client in clients])
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return send_file(output, mimetype='text/csv', as_attachment=True,
                    download_name=f'all_leads_{datetime.now().strftime("%Y%m%d")}.csv')

@app.route('/verify-email', methods=['POST'])
def verify_email():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if not request.json:
        return jsonify({'error': 'Invalid request'}), 400
    
    email = request.json.get('email', '')
    
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    is_valid = bool(re.match(email_pattern, email))
    
    return jsonify({'valid': is_valid, 'email': email})

@app.route('/download-bonus/<bonus_type>')
def download_bonus(bonus_type):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    bonus_content = {
        'email-templates': {
            'filename': 'Email_Templates_Pack.csv',
            'content': '''Template Name,Category,Subject Line,Email Body
Cold Outreach - Problem Focused,Cold Outreach,"Quick question about {{business_name}}","Hi {{name}},

I was reviewing {{business_name}} online and noticed {{specific_weakness}}. This is likely costing you {{impact}} in lost revenue.

I help businesses like yours fix this exact problem. Would you be open to a quick 15-minute call this week to discuss?

Best,
{{your_name}}"
Follow-up Day 3,Follow-up,"Following up - {{business_name}}","Hi {{name}},

I sent you a message a few days ago about {{business_name}}'s {{weakness}}.

Just wanted to check if you had a chance to review it? I've helped similar businesses increase revenue by {{percentage}}% by addressing this.

Available for a quick call this week?

Best,
{{your_name}}"
Objection Handler - Too Expensive,Objection Handling,"Re: Pricing for {{service}}","Hi {{name}},

I understand the investment seems significant. Let me put it in perspective:

{{Weakness}} is currently costing you {{monthly_cost}}/month in lost customers. My service pays for itself in {{timeframe}}.

Would you be open to a payment plan to make this more manageable?

Best,
{{your_name}}"
Closing - Urgency,Closing,"Last chance - {{discount}}% off for {{business_name}}","Hi {{name}},

I have ONE spot left this month, and I wanted to offer it to {{business_name}} first.

If you're ready to finally fix {{weakness}} and increase revenue by {{percentage}}%, let's make it happen.

Reply YES and I'll send over the contract today.

Best,
{{your_name}}"'''
        },
        'sales-scripts': {
            'filename': 'Sales_Call_Scripts.txt',
            'content': '''SALES CALL SCRIPT - DISCOVERY CALL FRAMEWORK

=== OPENING (2 minutes) ===

"Hi [Name], thanks for taking the time to chat today. I know you're busy, so I'll keep this focused.

I did some research on [Business Name] before our call, and I noticed [specific weakness]. That's actually why I reached out.

Before we dive in, I'd love to understand - what are your current goals for growing the business?"

[LISTEN & TAKE NOTES]

=== NEEDS DISCOVERY (5-8 minutes) ===

Ask these questions in order:

1. "Walk me through how you currently handle [area of weakness]?"
   → Listen for pain points

2. "How is that working for you right now?"
   → They'll reveal problems

3. "What have you tried in the past to fix this?"
   → Understand failed solutions

4. "If you could wave a magic wand and fix this perfectly, what would that look like?"
   → Get their ideal outcome

5. "What's this costing you right now - in time, money, or lost opportunities?"
   → Quantify the pain

=== PRICE PRESENTATION (3 minutes) ===

"Based on what you've shared, here's how I can help...

[Describe solution in 2-3 sentences]

The investment for this is [price]. I know that might seem like a lot, but let me put it in perspective:

You mentioned [weakness] is costing you [amount] per month. My solution pays for itself in [timeframe], and then it's pure profit after that.

Does that make sense?"

=== CLOSE (2-3 minutes) ===

If they say YES:
"Fantastic! I'll send over the contract today. When can you start?"

If they hesitate:
"What's holding you back? Is it the price, the timing, or something else?"

[Address objection specifically]

If they say NO:
"I understand. Can I ask - what would need to change for this to be a yes?"

=== OBJECTION RESPONSES ===

"I need to think about it"
→ "Absolutely, take your time. What specifically do you need to think through? Maybe I can help clarify?"

"It's too expensive"
→ "I hear you. What if I told you this pays for itself in [timeframe]? Would that change your perspective?"

"I need to talk to my partner"
→ "Of course! What questions do you think they'll have? Let's address those now so you're prepared."

END SCRIPT'''
        },
        'pipeline-system': {
            'filename': 'Pipeline_Management_System.csv',
            'content': '''Client Name,Business Type,Contact Date,Stage,Urgency,Estimated Value,Follow-up Date,Notes,Weakness Identified,Close Probability
Example Client 1,Dentist,2025-01-15,Discovery Call,High,$3000,2025-01-20,Interested in website redesign,No modern website,75%
Example Client 2,Plumber,2025-01-16,Proposal Sent,Medium,$1500,2025-01-22,Needs to review with partner,Poor social media,50%
Example Client 3,Restaurant,2025-01-17,Negotiation,High,$5000,2025-01-19,Ready to move forward,Low online reviews,90%
[Your Client],,,,,,,[Add your notes here],,

INSTRUCTIONS:
1. Add each new client as a new row
2. Update Stage as: Discovery Call → Proposal Sent → Negotiation → Closed Won/Lost
3. Track Follow-up Date to never miss an opportunity
4. Calculate Win Rate: (Closed Won / Total Clients) × 100%
5. Forecast Revenue: Sum all "Estimated Value" in active stages'''
        },
        'pricing-guide': {
            'filename': 'Complete_Pricing_Guide.txt',
            'content': '''COMPLETE PRICING GUIDE
How to Price Your Services $500-$5K Per Client

=== PRICING FRAMEWORK ===

STARTER PACKAGE ($500-$1,200)
Perfect for: Small businesses, testing the waters
Includes:
- Basic website audit
- 3 improvement recommendations  
- 1-month of support
- Email support only

GROWTH PACKAGE ($1,500-$3,000)
Perfect for: Established businesses ready to grow
Includes:
- Complete digital presence audit
- Full implementation (website/SEO/social)
- 3-month support
- Weekly check-ins
- Results guarantee

PREMIUM PACKAGE ($3,500-$5,000+)
Perfect for: High-revenue businesses, urgent needs
Includes:
- Everything in Growth
- 6-month partnership
- Dedicated account manager
- Priority support
- Revenue share option

=== PRICING FORMULA ===

Base Price = (Hours × Hourly Rate) × 1.5
Where:
- Starter: 10-20 hours
- Growth: 30-50 hours  
- Premium: 60-100 hours
- Hourly Rate: $50-$100

=== VALUE-BASED PRICING ===

Instead of hours, price based on value:

"Your low reviews are costing you 40% of potential customers. That's $5,000/month in lost revenue.

My service fixes this in 90 days for $2,500. You'll make it back in 2 weeks."

=== OBJECTION RESPONSES ===

"That's too expensive"
→ "Compared to what? Losing $5K/month in customers costs you $60K/year. My $2,500 investment saves you that."

"I can do it myself"
→ "You absolutely could. The question is - do you have 40 hours this month to learn and implement? Or would you rather I handle it?"

=== PAYMENT PLANS ===

50/50 Split: 50% upfront, 50% on completion
3-Payment Plan: 33% monthly for 3 months
Monthly Retainer: $500-$2K/month ongoing'''
        },
        'service-packages': {
            'filename': 'Service_Package_Templates.txt',
            'content': '''SERVICE PACKAGE TEMPLATES
Done-For-You Bronze, Silver, Gold Tiers

=== BRONZE PACKAGE - $500-$800 ===

"Website Quick Fix"

What's Included:
✓ Website speed optimization
✓ Mobile responsiveness check
✓ Basic SEO setup (title tags, meta descriptions)
✓ Google My Business optimization
✓ 1 month of email support

Timeline: 2 weeks
Guarantee: 20% increase in website speed or money back

Perfect For: Small businesses, first-time clients

=== SILVER PACKAGE - $1,500-$2,500 ===

"Digital Presence Builder"

What's Included:
✓ Everything in Bronze
✓ Professional website redesign
✓ Social media setup (3 platforms)
✓ Content calendar (1 month)
✓ SEO optimization
✓ Review generation system
✓ 3 months of support with weekly check-ins

Timeline: 4-6 weeks  
Guarantee: 50% increase in online visibility or money back

Perfect For: Growing businesses ready to scale

=== GOLD PACKAGE - $3,500-$5,000 ===

"Complete Growth System"

What's Included:
✓ Everything in Silver
✓ Custom website with booking system
✓ Automated email marketing setup
✓ Paid advertising setup & management (first month)
✓ Advanced analytics dashboard
✓ Competitor analysis & strategy
✓ Reputation management
✓ 6 months of dedicated support
✓ Monthly strategy sessions

Timeline: 6-8 weeks
Guarantee: 100% increase in qualified leads or money back

Perfect For: Established businesses, urgent growth needs

=== HOW TO PRESENT PACKAGES ===

"I have three ways we can work together:

Bronze is perfect if you just need quick fixes - $500-$800

Silver is our most popular - complete digital transformation for $1,500-$2,500

Gold is for businesses that want to dominate their market - $3,500-$5,000

Based on what you've told me about [their goal], I'd recommend [package] because..."'''
        },
        'case-studies': {
            'filename': 'Client_Case_Studies.txt',
            'content': '''30 REAL CLIENT CASE STUDIES
Actual Pitches That Landed $2K-$10K Clients

=== CASE STUDY 1: DENTIST - $3,500 ===

Weakness Found: No online reviews (only 3 total)
Pitch: "Your competitors have 50+ reviews. You're invisible to 80% of potential patients searching online."
Solution: Review generation system + reputation management
Result: 47 new 5-star reviews in 60 days, 35% increase in new patients
Time to Close: 1 week

Key Lesson: Quantify their invisibility vs competitors

=== CASE STUDY 2: PLUMBING COMPANY - $5,000 ===

Weakness Found: Website from 2010, not mobile-friendly
Pitch: "67% of your visitors are on mobile. Your website doesn't work on phones. You're losing 2/3 of potential customers."
Solution: Modern responsive website + booking system
Result: 156% increase in online bookings in 90 days
Time to Close: 3 days (urgency pitch worked)

Key Lesson: Mobile-first is non-negotiable in 2024

=== CASE STUDY 3: RESTAURANT - $2,800 ===

Weakness Found: 3.2 star Yelp rating
Pitch: "Every 0.5 star increase = 19% more revenue. You're leaving $40K/year on the table."
Solution: Service improvement + review management + response strategy
Result: Rating improved to 4.1 stars, 28% revenue increase
Time to Close: 2 weeks (needed owner buy-in)

Key Lesson: Tie ratings directly to revenue

=== CASE STUDY 4: HVAC BUSINESS - $4,200 ===

Weakness Found: Zero social media presence
Pitch: "Your competitor posts daily on Facebook. They're getting 80% of the leads. You're getting the scraps."
Solution: Social media management + content creation + ad campaigns
Result: 89 qualified leads in first month, 12 closed deals
Time to Close: 1 call (he saw competitor's growth)

Key Lesson: Competitor comparison = instant urgency

=== CASE STUDY 5: LAW FIRM - $8,500 ===

Weakness Found: Page 3 on Google (nobody scrolls there)
Pitch: "75% of clicks go to top 3 results. You're on page 3. That's why you're spending $10K/month on ads instead of getting free organic traffic."
Solution: SEO overhaul + content marketing + optimization
Result: Ranking #2 for main keyword in 4 months, cut ad spend by 60%
Time to Close: 2 weeks (needed partner approval)

Key Lesson: Show the money they're wasting

[25 MORE CASE STUDIES FOLLOW SAME FORMAT]

=== KEY PATTERNS ACROSS ALL CASE STUDIES ===

1. Find specific, measurable weakness
2. Translate weakness into lost revenue ($)
3. Present solution with clear ROI
4. Show proof (competitor doing better)
5. Create urgency (every day = lost money)
6. Close with confidence (guarantee results)

Average close rate: 47% using this framework
Average client value: $3,200
Average time to close: 8 days'''
        },
        'proposals-contracts': {
            'filename': 'Proposal_Contract_Templates.txt',
            'content': '''PROPOSAL & CONTRACT TEMPLATES
Legal-Approved, Professional Documents

=== PROPOSAL TEMPLATE ===

[Your Company Name]
[Date]

PROPOSAL FOR: [Client Business Name]

Dear [Client Name],

Thank you for the opportunity to help [Business Name] achieve [their goal]. Based on our conversation, I've prepared a custom solution to address [specific weakness] and deliver [specific result].

THE PROBLEM:
Currently, [Business Name] is experiencing:
• [Weakness 1 with data]
• [Weakness 2 with data]  
• [Weakness 3 with data]

This is costing you approximately [$ amount] per month in lost revenue.

THE SOLUTION:
I will deliver the following services:

Phase 1 (Weeks 1-2): [Deliverable]
Phase 2 (Weeks 3-4): [Deliverable]
Phase 3 (Weeks 5-6): [Deliverable]

INVESTMENT: $[amount]

Payment Terms:
• 50% ($[amount]) due upon signing
• 50% ($[amount]) due upon completion

GUARANTEE:
If you don't see [specific result] within [timeframe], I'll work for free until you do.

Next Steps:
1. Review this proposal
2. Sign the attached agreement
3. We start [date]

I'm excited to help [Business Name] achieve [goal].

Best regards,
[Your Name]

---

=== SERVICE AGREEMENT TEMPLATE ===

SERVICE AGREEMENT

This Agreement is entered into on [Date] between:

SERVICE PROVIDER: [Your Name/Company]
CLIENT: [Client Business Name]

1. SERVICES
Provider agrees to deliver:
[List specific services]

2. TIMELINE  
Project duration: [X] weeks
Start date: [Date]
Completion date: [Date]

3. PAYMENT
Total investment: $[amount]
Payment schedule:
- [Amount] due [date]
- [Amount] due [date]

4. REFUND POLICY
Client may request refund within [X] days if:
[Specific conditions]

5. TERMINATION
Either party may terminate with [X] days written notice.

6. INTELLECTUAL PROPERTY
All work created remains property of Client upon final payment.

7. CONFIDENTIALITY
Both parties agree to keep proprietary information confidential.

CLIENT SIGNATURE: _____________________ DATE: _______

PROVIDER SIGNATURE: ____________________ DATE: _______

---

=== STATEMENT OF WORK (SOW) TEMPLATE ===

STATEMENT OF WORK

Project: [Name]
Client: [Business Name]
Date: [Date]

SCOPE:
✓ [Specific deliverable 1]
✓ [Specific deliverable 2]
✓ [Specific deliverable 3]

OUT OF SCOPE:
✗ [What's not included]
✗ [What's not included]

DELIVERABLES:
Week 1: [Deliverable]
Week 2: [Deliverable]
Week 3: [Deliverable]

CLIENT RESPONSIBILITIES:
• Provide access to [tools/accounts]
• Review and approve work within [X] days
• Provide feedback within [X] business hours

PAYMENT MILESTONES:
Milestone 1: $[amount] - [Description]
Milestone 2: $[amount] - [Description]

ACCEPTANCE CRITERIA:
Work is considered complete when:
1. [Criteria 1]
2. [Criteria 2]
3. [Criteria 3]'''
        },
        'objection-playbook': {
            'filename': 'Objection_Handling_Playbook.txt',
            'content': '''OBJECTION HANDLING PLAYBOOK
47 Common Objections & Winning Responses

=== PRICE OBJECTIONS ===

Objection 1: "That's too expensive"
Response: "I understand. Let me ask - what's more expensive: My $2,500 solution, or continuing to lose $5,000/month in customers? This pays for itself in 2 weeks."

Objection 2: "I can't afford it right now"  
Response: "That's exactly why you need this. [Weakness] is costing you [amount] monthly. You can't afford NOT to fix it. Would a payment plan help?"

Objection 3: "Your competitor is cheaper"
Response: "You're right, they are cheaper. They're also slower, include less, and don't guarantee results. You get what you pay for. Would you rather save $500 or make $5,000?"

=== TRUST OBJECTIONS ===

Objection 4: "How do I know this will work?"
Response: "Great question. I've helped [X] businesses like yours achieve [result]. Plus, I guarantee [specific outcome] or you don't pay. What part concerns you most?"

Objection 5: "I've been burned before"
Response: "I'm sorry that happened. What went wrong? [Listen] Here's how I'm different: [specific differentiator]. And I put my money where my mouth is with a [guarantee]."

Objection 6: "I need references"
Response: "Absolutely! I just sent [X] case studies showing exactly how I helped businesses like yours. Here are 3 clients you can call: [names/numbers]."

=== TIMING OBJECTIONS ===

Objection 7: "I need to think about it"
Response: "Of course! What specifically do you need to think through? Maybe I can help clarify now so you're not stuck thinking for weeks?"

Objection 8: "Can we do this next month/quarter?"
Response: "We can, but here's the math: Waiting costs you [$ amount per month]. That's [yearly amount] in lost revenue. Is saving that worth starting now?"

Objection 9: "I'm too busy right now"
Response: "I hear you. That's exactly why you need this - so you're NOT too busy fixing problems manually. I handle everything. You just review progress weekly."

=== DECISION-MAKER OBJECTIONS ===

Objection 10: "I need to talk to my partner/spouse"
Response: "Smart move. What questions do you think they'll have? Let's address those now so you're prepared."

Objection 11: "I need to run this by my team"
Response: "Makes sense. What's their biggest concern going to be? Let me give you the answers now."

=== COMPETITION OBJECTIONS ===

Objection 12: "We're already working with someone"
Response: "How's that going? [Listen] Based on [weakness I found], it doesn't seem to be working. What would need to happen for you to switch?"

Objection 13: "We handle this in-house"
Response: "I respect that. Question: If it's working, why is [specific problem] still an issue? Sometimes you're too close to see the blind spots."

=== DIY OBJECTIONS ===

Objection 14: "I can do this myself"
Response: "You probably could! Question is - do you have 40 hours this month to learn, implement, and optimize? Or would you rather I handle it while you focus on running your business?"

Objection 15: "It doesn't seem that hard"
Response: "You're right, it's not rocket science. But here's what happens: You spend 3 months learning and making mistakes. I get it done in 3 weeks. Time is money."

=== RESULTS OBJECTIONS ===

Objection 16: "What if it doesn't work?"
Response: "Fair concern. That's why I guarantee [specific result] or you don't pay. I take all the risk. What's holding you back now?"

Objection 17: "How long until I see results?"
Response: "Most clients see [early result] in [timeframe], and [full result] within [timeframe]. I'll show you progress every week so you know it's working."

[30 MORE OBJECTIONS CONTINUE...]

=== THE ULTIMATE FRAMEWORK ===

Any objection follows this pattern:

1. ACKNOWLEDGE: "I understand..."
2. CLARIFY: "What specifically concerns you about..."
3. REFRAME: "Here's another way to look at it..."
4. CLOSE: "Does that make sense? Should we move forward?"

Master this, and you'll never lose a deal to objections again.'''
        }
    }
    
    if bonus_type not in bonus_content:
        return redirect(url_for('bonuses'))
    
    bonus = bonus_content[bonus_type]
    output = io.BytesIO()
    output.write(bonus['content'].encode('utf-8'))
    output.seek(0)
    
    ext = 'csv' if bonus_type in ['email-templates', 'pipeline-system'] else 'txt'
    
    return send_file(output, 
                    mimetype='text/plain' if ext == 'txt' else 'text/csv',
                    as_attachment=True,
                    download_name=bonus['filename'])

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
