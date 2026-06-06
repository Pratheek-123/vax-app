from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:910819@localhost/vaxapp'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ===================== PATIENT TABLE =====================

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    age = db.Column(db.Integer)

    gender = db.Column(db.String(20))

    phone = db.Column(db.String(20))

    vaccines = db.relationship(
        'Vaccine',
        backref='patient',
        cascade='all, delete'
    )

# ===================== VACCINE TABLE =====================

class Vaccine(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    vaccine_name = db.Column(db.String(100))

    vaccine_date = db.Column(db.Date)

    next_due_date = db.Column(db.Date)

    vaccine_taken = db.Column(
        db.Boolean,
        default=False
    )

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey('patient.id')
    )

# ===================== HOME =====================

@app.route('/')
def index():

    search = request.args.get('search', '')

    if search:
        patients = Patient.query.filter(
            Patient.name.contains(search)
        ).all()
    else:
        patients = Patient.query.all()

    today = date.today()

    total = 0
    protected = 0
    upcoming = 0
    missed = 0

    records = []

    for patient in patients:

        for vaccine in patient.vaccines:

            total += 1

            if vaccine.vaccine_taken:

                status = "Vaccinated"

            elif today > vaccine.next_due_date:

                  status = "Missed"
                  missed += 1

            elif today == vaccine.next_due_date:

                  status = "Due Today"
                  upcoming += 1

            else:

                  status = "Protected"
                  protected += 1

            records.append({
    "id": vaccine.id,
    "patient_id": patient.id,
    "name": patient.name,
    "vaccine": vaccine.vaccine_name,
    "vaccine_date": vaccine.vaccine_date,
    "next_due_date": vaccine.next_due_date,
    "status": status,
    "taken": vaccine.vaccine_taken
})

    return render_template(
        "index.html",
        records=records,
        total=total,
        protected=protected,
        upcoming=upcoming,
        missed=missed
    )

# ===================== REGISTER PATIENT =====================

@app.route('/add_user', methods=['GET', 'POST'])
def add_user():

    if request.method == 'POST':

        patient = Patient(
            name=request.form['name'],
            age=request.form['age'],
            gender=request.form['gender'],
            phone=request.form['phone']
        )

        db.session.add(patient)
        db.session.commit()

        return redirect('/')

    return render_template('add_user.html')

# ===================== ADD VACCINE =====================

@app.route('/add_vaccine', methods=['GET', 'POST'])
def add_vaccine():

    patients = Patient.query.all()

    if request.method == 'POST':

        vaccine_date = datetime.strptime(
            request.form['vaccine_date'],
            '%Y-%m-%d'
        ).date()

        next_due_date = datetime.strptime(
            request.form['next_due_date'],
            '%Y-%m-%d'
        ).date()

        vaccine = Vaccine(
            vaccine_name=request.form['vaccine_name'],
            vaccine_date=vaccine_date,
            next_due_date=next_due_date,
            patient_id=request.form['patient_id']
        )

        db.session.add(vaccine)
        db.session.commit()

        return redirect('/')

    return render_template(
        'add_vaccine.html',
        patients=patients
    )

# ===================== UPDATE =====================

@app.route('/update_vaccine/<int:id>',
           methods=['GET', 'POST'])
def update_vaccine(id):

    vaccine = Vaccine.query.get_or_404(id)

    if request.method == 'POST':

        vaccine.vaccine_name = request.form['vaccine_name']

        vaccine.vaccine_date = datetime.strptime(
            request.form['vaccine_date'],
            '%Y-%m-%d'
        ).date()

        vaccine.next_due_date = datetime.strptime(
            request.form['next_due_date'],
            '%Y-%m-%d'
        ).date()

        db.session.commit()

        return redirect('/')

    return render_template(
        'update_vaccine.html',
        vaccine=vaccine
    )

# ===================== DELETE =====================

@app.route('/delete_vaccine/<int:id>')
def delete_vaccine(id):

    vaccine = Vaccine.query.get_or_404(id)

    db.session.delete(vaccine)

    db.session.commit()

    return redirect('/')

@app.route('/delete_patient/<int:id>')
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    return redirect('/')

@app.route('/mark_taken/<int:id>')
def mark_taken(id):

    vaccine = Vaccine.query.get_or_404(id)

    vaccine.vaccine_taken = True

    db.session.commit()

    return redirect('/')

# ===================== MAIN =====================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)