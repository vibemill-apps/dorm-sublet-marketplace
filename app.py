import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')

# ── In-memory database (slop tier) ──
listings = []
counter = 0

# ── Seed data: 5 schools, mock dorm sublets ──
SEED_LISTINGS = [
    {
        'id': 1,
        'title': 'Cozy Single in Harper Hall',
        'school': 'State University',
        'price': 450,
        'currency': 'Campus Credits',
        'description': 'Lofted bed, mini-fridge, window AC. RA is chill, noise complaints: 2 (all from same neighbor). Available spring semester.',
        'photo': '/static/dorm1.jpg',
        'amenities': ['Lofted bed', 'Mini-fridge', 'Window AC'],
        'ra_strictness': 'Chill',
        'noise_complaints': 2,
        'proximity_campus': '0.2 mi',
        'available_from': '2025-01-15',
        'available_to': '2025-05-20',
        'owner': 'Alex M.',
        'status': 'available',
        'interests': 3,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'title': 'Double Room – West Campus',
        'school': 'State University',
        'price': 320,
        'currency': 'Campus Credits',
        'description': 'Share with a quiet CS major. Lofted bed, blackout curtains. RA is super strict (quiet hours 10pm). 0 noise complaints.',
        'photo': '/static/dorm2.jpg',
        'amenities': ['Lofted bed', 'Blackout curtains', 'Desk lamp'],
        'ra_strictness': 'Strict',
        'noise_complaints': 0,
        'proximity_campus': '0.5 mi',
        'available_from': '2025-02-01',
        'available_to': '2025-06-15',
        'owner': 'Jordan K.',
        'status': 'available',
        'interests': 1,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 3,
        'title': 'Premium Suite – North Quad',
        'school': 'Private College',
        'price': 700,
        'currency': 'Campus Credits',
        'description': 'Private room in a 2-person suite. Private bathroom, mini-fridge, microwave, lofted bed. RA never seen. 1 noise complaint (party).',
        'photo': '/static/dorm3.jpg',
        'amenities': ['Private bathroom', 'Mini-fridge', 'Microwave', 'Lofted bed'],
        'ra_strictness': 'MIA',
        'noise_complaints': 1,
        'proximity_campus': '0.1 mi',
        'available_from': '2025-01-10',
        'available_to': '2025-05-25',
        'owner': 'Sam R.',
        'status': 'available',
        'interests': 7,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 4,
        'title': 'Budget Spot – East Dorm',
        'school': 'Community College',
        'price': 200,
        'currency': 'Campus Credits',
        'description': 'Simple room, bed and desk. Shared bathroom down the hall. RA is a grad student, pretty lenient. 3 noise complaints (thin walls).',
        'photo': '/static/dorm4.jpg',
        'amenities': ['Bed', 'Desk', 'Shared bathroom'],
        'ra_strictness': 'Lenient',
        'noise_complaints': 3,
        'proximity_campus': '0.8 mi',
        'available_from': '2025-03-01',
        'available_to': '2025-07-01',
        'owner': 'Taylor W.',
        'status': 'available',
        'interests': 0,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 5,
        'title': 'The Penthouse (Top Floor, No Elevator)',
        'school': 'Tech Institute',
        'price': 550,
        'currency': 'Campus Credits',
        'description': 'Lofted bed, mini-fridge, air fryer, smart lights. 5th floor walkup. RA is a senior who doesn\'t care. 0 noise complaints (you\'re alone up here).',
        'photo': '/static/dorm5.jpg',
        'amenities': ['Lofted bed', 'Mini-fridge', 'Air fryer', 'Smart lights'],
        'ra_strictness': 'Non-existent',
        'noise_complaints': 0,
        'proximity_campus': '0.3 mi',
        'available_from': '2025-01-20',
        'available_to': '2025-05-30',
        'owner': 'Morgan P.',
        'status': 'available',
        'interests': 12,
        'created_at': datetime.now().isoformat()
    }
]

for s in SEED_LISTINGS:
    listings.append(s)
    counter = s['id']

# ── Login decorator (session-based, mean_good-ish) ──
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in first.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        if username:
            session['username'] = username
            flash(f'Welcome, {username}!')
            return redirect(url_for('index'))
        else:
            flash('Username cannot be empty.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out.')
    return redirect(url_for('index'))

@app.route('/')
def index():
    school_filter = request.args.get('school', '').strip()
    search_query = request.args.get('q', '').strip().lower()

    results = listings[:]
    if school_filter:
        results = [l for l in results if l['school'].lower() == school_filter.lower()]
    if search_query:
        results = [l for l in results if search_query in l['title'].lower() or search_query in l['description'].lower()]

    # Get unique schools for filter
    schools = sorted(set(l['school'] for l in listings))
    return render_template('index.html', listings=results, schools=schools, selected_school=school_filter, search_query=request.args.get('q', ''))

@app.route('/items/<int:item_id>')
def detail(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if not item:
        flash('Listing not found.')
        return redirect(url_for('index'))
    return render_template('detail.html', item=item)

@app.route('/post', methods=['GET', 'POST'])
@login_required
def post():
    global counter
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        school = request.form.get('school', '').strip()
        price = request.form.get('price', '').strip()
        description = request.form.get('description', '').strip()
        amenities = request.form.get('amenities', '').strip()
        ra_strictness = request.form.get('ra_strictness', '').strip()
        noise_complaints = request.form.get('noise_complaints', '0').strip()
        proximity = request.form.get('proximity', '').strip()
        avail_from = request.form.get('avail_from', '').strip()
        avail_to = request.form.get('avail_to', '').strip()

        if not title or not school or not price:
            flash('Title, school, and price are required.')
            return render_template('post.html')

        counter += 1
        new_listing = {
            'id': counter,
            'title': title,
            'school': school,
            'price': int(price) if price.isdigit() else 0,
            'currency': 'Campus Credits',
            'description': description,
            'photo': '/static/dorm_placeholder.jpg',
            'amenities': [a.strip() for a in amenities.split(',') if a.strip()],
            'ra_strictness': ra_strictness if ra_strictness else 'Unknown',
            'noise_complaints': int(noise_complaints) if noise_complaints.isdigit() else 0,
            'proximity_campus': proximity if proximity else 'N/A',
            'available_from': avail_from if avail_from else 'TBD',
            'available_to': avail_to if avail_to else 'TBD',
            'owner': session['username'],
            'status': 'available',
            'interests': 0,
            'created_at': datetime.now().isoformat()
        }
        listings.append(new_listing)
        flash('Listing posted!')
        return redirect(url_for('index'))
    return render_template('post.html')

@app.route('/interested/<int:item_id>')
@login_required
def interested(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if item:
        item['interests'] += 1
        flash(f"You've expressed interest in '{item['title']}'!")
    else:
        flash('Listing not found.')
    return redirect(url_for('detail', item_id=item_id))

@app.route('/mark_sold/<int:item_id>')
@login_required
def mark_sold(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if item and item['owner'] == session['username']:
        item['status'] = 'sold'
        flash('Listing marked as sold.')
    elif item:
        flash('You can only mark your own listings as sold.')
    else:
        flash('Listing not found.')
    return redirect(url_for('detail', item_id=item_id))

if __name__ == '__main__':
    app.run(debug=True)
# tweak
