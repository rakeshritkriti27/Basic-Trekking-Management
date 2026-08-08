from control.database import db
#db.Model ensures that the class is no regular class but equipped with SQLAlchemy
class user(db.Model):
    __tablename__="user"
    id=db.Column(db.Integer(), primary_key=True, autoincrement=True)
    name=db.Column(db.String(50), nullable=False)
    email=db.Column(db.String(50), nullable=False, unique=True)
    password=db.Column(db.String(100), nullable=False)
    role=db.Column(db.String(20), nullable=False)
    phone=db.Column(db.String(15), nullable=True)
    status=db.Column(db.String(15), nullable=False)

    #staff_x_profile=db.relationship("staff_profile", backref="user", uselist=False)
    #bookings=db.relationship("booking", backref="user")
    #assigned_treks=db.relationship("trek", backref="staff")

class staff_profile(db.Model):
    __tablename__ = "staff_profile"

    id = db.Column(db.Integer(), primary_key=True, autoincrement=True)

    user_id = db.Column(
        db.Integer(),
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )

    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date(), nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    emergency_contact = db.Column(db.String(15), nullable=True)
    blood_group = db.Column(db.String(5), nullable=True)
    experience_years = db.Column(db.Integer(), nullable=True)


class trek(db.Model):
    __tablename__="trek"
    id=db.Column(db.Integer(), primary_key=True, autoincrement=True)
    name=db.Column(db.String(50), nullable=False)
    location=db.Column(db.String(100), nullable=False)
    difficulty=db.Column(db.String(20), nullable=False)
    duration=db.Column(db.Integer(), nullable=False)
    available_slots=db.Column(db.Integer(), nullable=False)
    staff_id=db.Column(db.Integer(), db.ForeignKey('user.id'))
    status=db.Column(db.String(20), nullable=False)
    start_date=db.Column(db.Date(), nullable=False)
    end_date=db.Column(db.Date(), nullable=False )
    description=db.Column(db.Text, nullable=True)



class booking(db.Model):
    __tablename__="booking"
    id=db.Column(db.Integer(), primary_key=True, autoincrement=True)
    users_id=db.Column(db.Integer(), db.ForeignKey('user.id'), nullable=False)
    trek_id=db.Column(db.Integer(), db.ForeignKey('trek.id'), nullable=False)
    booking_date=db.Column(db.Date(), nullable=False)
    booking_status=db.Column(db.String(20), nullable=False)
    payment_status=db.Column(db.String(20), nullable=False)
