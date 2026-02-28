from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from config import get_db
import random
import string
from datetime import date

app = Flask(__name__)
app.secret_key = 'medilink_secret_key'

def generate_unique_code():
    return 'PAT-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT * FROM doctors WHERE email=%s AND password=%s', (email, password))
        doctor = cursor.fetchone()
        if doctor:
            session['doctor_id'] = doctor['id']
            session['doctor_name'] = doctor['name']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid email or password')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', doctor_name=session['doctor_name'])

@app.route('/add_patient', methods=['POST'])
def add_patient():
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    data = request.form
    unique_code = generate_unique_code()
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''INSERT INTO patients (name, age, gender, contact, unique_code, hospital_id)
                      VALUES (%s, %s, %s, %s, %s, %s)''',
                   (data['name'], data['age'], data['gender'], data['contact'], unique_code, 1))
    db.commit()
    return jsonify({'success': True, 'unique_code': unique_code})

@app.route('/search', methods=['GET'])
def search():
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    query = request.args.get('query', '')
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute('''SELECT * FROM patients 
                      WHERE name LIKE %s OR unique_code LIKE %s''',
                   (f'%{query}%', f'%{query}%'))
    patients = cursor.fetchall()
    return render_template('search.html', patients=patients, query=query)

@app.route('/patient/<int:patient_id>')
def patient_detail(patient_id):
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute('SELECT * FROM patients WHERE id=%s', (patient_id,))
    patient = cursor.fetchone()
    cursor.execute('''SELECT mr.*, d.name as doctor_name 
                      FROM medical_records mr 
                      JOIN doctors d ON mr.doctor_id = d.id
                      WHERE mr.patient_id=%s ORDER BY mr.date DESC''', (patient_id,))
    records = cursor.fetchall()
    return render_template('patient.html', patient=patient, records=records)

@app.route('/add_record', methods=['POST'])
def add_record():
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    data = request.form
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''INSERT INTO medical_records (patient_id, doctor_id, diagnosis, symptoms, prescription, date)
                      VALUES (%s, %s, %s, %s, %s, %s)''',
                   (data['patient_id'], session['doctor_id'], data['diagnosis'],
                    data['symptoms'], data['prescription'], date.today()))
    db.commit()
    return redirect(url_for('patient_detail', patient_id=data['patient_id']))

@app.route('/symptom_search', methods=['GET'])
def symptom_search():
    if 'doctor_id' not in session:
        return redirect(url_for('login'))
    symptom = request.args.get('symptom', '')
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute('''SELECT p.name, p.unique_code, mr.symptoms, mr.diagnosis, mr.prescription
                      FROM medical_records mr
                      JOIN patients p ON mr.patient_id = p.id
                      WHERE mr.symptoms LIKE %s''', (f'%{symptom}%',))
    results = cursor.fetchall()
    return jsonify(results)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)