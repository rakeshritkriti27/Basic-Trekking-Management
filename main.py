#trying basic flask app
from flask import Flask, render_template, request, redirect, url_for, session
#control folder stores sqlalchemy db info so ...
from control.database import db #db=an object
from control import model
from control.model import *
from control.config import config
from datetime import datetime, date


app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///database.db' 
#can be replaced with external file import
app.config.from_object(config)
db.init_app(app)
with app.app_context():
    db.create_all()

#predefined admin creation
def create_admin():
    admin=user.query.filter_by(role="admin").first()
    if admin is None:
        admin= user(name="Admin", email="admin@trek.com", password="admin123", role='admin', phone=None, status="active")
        db.session.add(admin)#add then commit
        db.session.commit()    

        print("Admin created sucessfully!")
    else:
        print("Admin already exists!")


with app.app_context():
    db.create_all()
    create_admin()


@app.route('/')#home
def home():
    return render_template("home.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method=='GET':
        return render_template("login.html")
    try_user=user.query.filter_by(email=request.form["Email"]).first() 
    print(request.form)
    print(request.form["Email"])
    print(try_user)
    # we are requesting to query out row where user table's email column 
    # has value that is passed to form input named "Email" in login.html 
    if try_user is None: #not found in database
        return "User not Found"
    
    if try_user.status == "blacklisted":
        return "Your account has been blacklisted."
    
    if try_user.password != request.form["Password"]:
        return "Incorrect password"

    session["user_id"] = try_user.id
    
    if try_user.role.strip().lower() == "admin":
        return redirect(url_for("admin_dash"))
    
    elif try_user.role.strip().lower()=="staff":
        if try_user.status.strip().lower() != "active":
            return "Waiting for Admin Approval"
        
        return redirect(url_for('staff_dash'))
    
    else:
        return redirect(url_for("user_dash"))
           

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    #print(request.form)
    #return "Form received successfully!"

    #check if email already registered
    existing_user=user.query.filter_by(email=request.form["Email"]).first()
    if existing_user is not None:
        return "Email already registered"

    # decide role and status
    role=request.form["role"]
    if role=="staff":
        stat="pending"
    else:
        stat="active"    

    # create user    
    new_user=user(
    name=request.form['Name'],#inside brackets is form input names
    email=request.form['Email'],
    password=request.form['Password'],
    phone=request.form['Phone'],
    role=role,
    status=stat #var names must match user table col names
    )
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('login')) #url_for(function_name) or ('relative route..eg: /login')
    


@app.route("/admin_dashboard")
def admin_dash():

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_user = user.query.get(session["user_id"])

    if current_user.role != "admin":
        return "Access Denied"

    #TREK
    trek_search = request.args.get("trek_search")

    if trek_search:

        if trek_search.isdigit():

            all_treks = trek.query.filter_by(id=int(trek_search)).all()

        else:

            all_treks = trek.query.filter(trek.name.contains(trek_search)).all()

    else:

        all_treks = trek.query.all()

    #PENDING STAFF    
    pending_staff = user.query.filter_by(
    role="staff",
    status="pending"
    ).all()
    staff_dict={}
    for t in all_treks:
        if t.staff_id:
            s = user.query.get(t.staff_id)
            staff_dict[t.id] = s.name
        else:
            staff_dict[t.id] = "Not Assigned"
### USER
    # TREKKERS
    trekker_search = request.args.get("trekker_search")

    if trekker_search:

        if trekker_search.isdigit():
            all_trekkers = user.query.filter_by(id=int(trekker_search),role="user").all()
        else:
            all_trekkers = user.query.filter(user.name.contains(trekker_search),user.role == "user").all()

    else:
        all_trekkers = user.query.filter_by(role="user").all()


# STAFF
    staff_search = request.args.get("staff_search")

    if staff_search:

        if staff_search.isdigit():
            all_staff = user.query.filter_by(id=int(staff_search),role="staff").all()
        else:
            all_staff = user.query.filter(user.name.contains(staff_search),user.role == "staff").all()

    else:
        all_staff = user.query.filter_by(role="staff").all()
####STATS
    total_users = user.query.filter_by(role="user").count()
    total_staff = user.query.filter_by(role="staff").count()
    total_treks = trek.query.count()
    total_bookings = booking.query.count()
#### 
    return render_template(
        "admin_dash.html",
        all_treks=all_treks, 
        pending_staff=pending_staff, 
        staff_dict=staff_dict,
        total_users=total_users, 
        total_staff=total_staff, 
        total_treks=total_treks, 
        total_bookings=total_bookings, 
        all_trekkers=all_trekkers, all_staff=all_staff
    )

@app.route("/staff_details/<int:user_id>")
def staff_details(user_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_user = user.query.get(session["user_id"])

    if current_user.role != "admin":
        return "Access Denied"

    selected_staff = user.query.get_or_404(user_id)

    if selected_staff.role != "staff":
        return "Access Denied"

    profile = staff_profile.query.filter_by(
        user_id=selected_staff.id
    ).first()

    return render_template(
        "staff_details.html",
        selected_staff=selected_staff,
        profile=profile
    )

@app.route("/staff_profile", methods=["GET", "POST"])
def staff_profile_update():

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_staff = user.query.get(session["user_id"])

    if current_staff.role != "staff":
        return "Access Denied"

    profile = staff_profile.query.filter_by(
        user_id=current_staff.id
    ).first()

    if request.method == "GET":
        return render_template(
            "staff_profile.html",
            current_staff=current_staff,
            profile=profile
        )

    if profile is None:
        profile = staff_profile(
            user_id=current_staff.id
        )
        db.session.add(profile)

    profile.first_name = request.form["first_name"]
    profile.last_name = request.form["last_name"]
    profile.dob = datetime.strptime(
        request.form["dob"], "%Y-%m-%d"
    ).date() if request.form["dob"] else None
    profile.gender = request.form["gender"]
    profile.emergency_contact = request.form["emergency_contact"]
    profile.blood_group = request.form["blood_group"]
    profile.experience_years = int(request.form["experience_years"])

    db.session.commit()

    return redirect(url_for("staff_dash"))

@app.route('/staff')
def staff_dash():

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_staff = user.query.get(session["user_id"])

    if current_staff.role != "staff":
        return "Access Denied"

    assigned_treks = trek.query.filter_by(
        staff_id=current_staff.id
    ).all()

    participant_count = {}

    for t in assigned_treks:
        participant_count[t.id] = booking.query.filter(booking.trek_id == t.id,booking.booking_status != "Cancelled").count()
        
    return render_template(
        "staff_dash.html",
        assigned_treks=assigned_treks,
        participant_count=participant_count
    )    


@app.route("/staff_trek/<int:trek_id>/participants")
def staff_participants(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_staff = user.query.get(session["user_id"])

    if current_staff.role != "staff":
        return "Access Denied"

    selected_trek = trek.query.get_or_404(trek_id)

    if selected_trek.staff_id != current_staff.id:
        return "Access Denied"

    participants = booking.query.filter(booking.trek_id == trek_id,booking.booking_status != "Cancelled").all()

    participant_users = []

    for b in participants:
        u = user.query.get(b.users_id)
        participant_users.append(u)

    return render_template(
        "staff_participants.html",
        selected_trek=selected_trek,
        participant_users=participant_users
    )

@app.route("/staff_update_slots/<int:trek_id>", methods=["GET", "POST"])
def staff_update_slots(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_staff = user.query.get(session["user_id"])

    if current_staff.role != "staff":
        return "Access Denied"

    selected_trek = trek.query.get_or_404(trek_id)

    if selected_trek.staff_id != current_staff.id:
        return "Access Denied"

    if request.method == "GET":
        return render_template(
            "staff_update_slots.html",
            selected_trek=selected_trek
        )

    selected_trek.available_slots = int(request.form["slots"])

    db.session.commit()

    return redirect(url_for("staff_dash"))

@app.route("/staff_update_status/<int:trek_id>", methods=["GET", "POST"])
def staff_update_status(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_staff = user.query.get(session["user_id"])

    if current_staff.role != "staff":
        return "Access Denied"

    selected_trek = trek.query.get(trek_id)

    if selected_trek.staff_id != current_staff.id:
        return "Access Denied"

    if request.method == "GET":
        return render_template(
            "staff_update_status.html",
            selected_trek=selected_trek
        )
    selected_trek.status = request.form["status"]

    if selected_trek.status == "Completed":

        completed_bookings = booking.query.filter_by(trek_id=selected_trek.id,booking_status="Booked").all()
     
        selected_trek.available_slots=0

        for b in completed_bookings:
            b.booking_status = "Completed"

    db.session.commit()

    return redirect(url_for("staff_dash"))


@app.route("/add_trek", methods=["GET","POST"])
def add_trek():

    if request.method=="GET":
        return render_template("add_trek.html")

    start_date = datetime.strptime(
    request.form["start_date"],
    "%Y-%m-%d"
    ).date()

    end_date = datetime.strptime(
    request.form["end_date"],
    "%Y-%m-%d"
    ).date()

    if end_date < start_date:
        return "End date cannot be before start date."

    if int(request.form["slots"]) <= 0:
        return "Slots must be greater than zero."

    new_trek= trek(
    name=request.form["name"],
    location=request.form["location"],
    difficulty=request.form["difficulty"],
    duration=request.form["duration"],
    available_slots=request.form["slots"],
    status="Open",
    start_date=start_date,
    end_date=end_date,
    description=request.form["description"]
    )
    db.session.add(new_trek)
    db.session.commit()
    return redirect(url_for("admin_dash"))

#---------EDIT -------
@app.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    selected_trek = trek.query.get(trek_id)
    approved_staff = user.query.filter_by(
    role="staff",
    status="active").all()

    if request.method == "GET":
        return render_template("edit_trek.html", selected_trek=selected_trek, approved_staff=approved_staff) #LHS is var name for calling in jinja html and RHS is var which stores query output
    selected_trek.name = request.form["name"]
    selected_trek.location = request.form["location"]
    selected_trek.difficulty = request.form["difficulty"]
    selected_trek.duration = request.form["duration"]
    selected_trek.available_slots = request.form["slots"]
    selected_trek.status=request.form["status"]

    start_date = datetime.strptime(request.form["start_date"],"%Y-%m-%d").date()

    end_date = datetime.strptime(request.form["end_date"],"%Y-%m-%d").date()

    if end_date < start_date:
        return "End date cannot be before start date."

    selected_trek.start_date = start_date
    selected_trek.end_date = end_date
    if end_date < start_date:
        return "End date cannot be before start date."

    if int(request.form["slots"]) <= 0:
        return "Slots must be greater than zero."

    if request.form["staff_id"]:
        selected_trek.staff_id = int(request.form["staff_id"])
    else:
        selected_trek.staff_id = None

    selected_trek.description = request.form["description"]

    db.session.commit()

    return redirect(url_for("admin_dash"))

@app.route("/delete_trek/<int:trek_id>")
def delete_trek(trek_id):
    selected_trek = trek.query.get(trek_id)
    db.session.delete(selected_trek)
    db.session.commit()
    return redirect(url_for("admin_dash"))
 
   
@app.route("/approve_staff/<int:user_id>")
def approve_staff(user_id):

    selected_staff = user.query.get(user_id)

    selected_staff.status = "active"

    db.session.commit()

    return redirect(url_for("admin_dash"))

@app.route("/toggle_user_status/<int:user_id>")
def toggle_user_status(user_id):

    selected_user = user.query.get_or_404(user_id)

    if selected_user.status == "active":
        selected_user.status = "blacklisted"
    else:
        selected_user.status = "active"

    db.session.commit()

    return redirect(url_for("admin_dash")) 

#USER DASHBOARD
@app.route("/user_dashboard")
def user_dash():
    if "user_id" not in session:
        return redirect(url_for("login"))

    current_user = user.query.get(session["user_id"])

    if current_user.role != "user":
        return "Access Denied"

    difficulty = request.args.get("difficulty")
    location = request.args.get("location")

    trek_query = trek.query.filter(trek.status!="Completed")

    if difficulty:
        trek_query = trek_query.filter_by(difficulty=difficulty)

    if location:
        trek_query = trek_query.filter(
            trek.location.contains(location)
        )

    all_treks = trek_query.all()

    return render_template(
        "user_dash.html",
        all_treks=all_treks
    )


@app.route("/update_profile", methods=["GET", "POST"])
def update_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_user = user.query.get(session["user_id"])

    if request.method == "GET":
        return render_template(
            "update_profile.html",
            current_user=current_user
        )

    current_user.name = request.form["name"]
    current_user.phone = request.form["phone"]

    db.session.commit()

    return redirect(url_for("user_dash"))

#TREK BOOKING
@app.route("/book_trek/<int:trek_id>")
def book_trek(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    selected_trek = trek.query.get(trek_id)
    if selected_trek.status != "Open":
        return "This trek is not open for booking."

    if selected_trek.available_slots <= 0:
        return "No Slots Available"

    existing_booking = booking.query.filter_by(users_id=session["user_id"],trek_id=trek_id,booking_status="Booked").first()

    if existing_booking:
        return "You have already booked this trek."
    new_booking = booking(
        users_id=session["user_id"],
        trek_id=trek_id,
        booking_date=date.today(),
        booking_status="Booked",
        payment_status="Pending"
    )

    db.session.add(new_booking)

    selected_trek.available_slots -= 1

    db.session.commit()

    return redirect(url_for("user_dash"))

#cancle booking
@app.route("/cancel_booking/<int:booking_id>")
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    selected_booking = booking.query.get_or_404(booking_id)

    if selected_booking.users_id != session["user_id"]:
        return "Access Denied"

    if selected_booking.booking_status == "Cancelled":
        return "Booking already cancelled"

    selected_booking.booking_status = "Cancelled"

    selected_trek = trek.query.get(selected_booking.trek_id)
    selected_trek.available_slots += 1

    db.session.commit()

    return redirect(url_for("my_bookings"))



#user booking history
@app.route("/my_bookings")
def my_bookings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    my_bookings = booking.query.filter_by(
        users_id=session["user_id"]
    ).all()

    trek_dict = {}

    for b in my_bookings:
        t = trek.query.get(b.trek_id)
        trek_dict[b.id] = t

    return render_template(
        "my_bookings.html",
        my_bookings=my_bookings,
        trek_dict=trek_dict
    )
@app.route("/booking_history")
def booking_history():

    all_bookings = booking.query.all()

    user_dict = {}
    trek_dict = {}

    for b in all_bookings:

        u = user.query.get(b.users_id)

        if u:
            user_dict[b.id] = u.name
        else:
            user_dict[b.id] = "Unknown"

        t = trek.query.get(b.trek_id)

        if t:
            trek_dict[b.id] = t.name
        else:
            trek_dict[b.id] = "Unknown"

    return render_template(
        "booking_history.html",
        all_bookings=all_bookings,
        user_dict=user_dict,
        trek_dict=trek_dict
    )
#logout

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))
   
if __name__=="__main__":
    app.run(debug=True)