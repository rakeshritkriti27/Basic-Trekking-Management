#trying basic flask app
from flask import Flask, render_template, request, redirect, url_for
#control folder stores sqlalchemy db info so ...
from control.database import db #db=an object
from control import model
from control.model import user
from control.config import config


app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///database.db' 
#can be replaced with external file import
app.config.from_object(config)
db.init_app(app)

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
    if try_user.password != request.form["Password"]:
        return "Incorrect password"
    if try_user.role.strip().lower() == "admin":
        return redirect(url_for("admin_dash"))
    elif try_user.role.strip().lower()=="staff":
        if try_user.status.strip().lower() != "approved":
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
    
@app.route('/user')#home
def user_dash():
    return render_template("user_dash.html")

@app.route('/admin')#home
def admin_dash():
    return render_template("admin_dash.html")

@app.route('/staff')#home
def staff_dash():
    return render_template("staff_dash.html")
    

'''@app.route('/login')
def about():
    return render_template("login.html")'''

if __name__=="__main__":
    app.run(debug=True)