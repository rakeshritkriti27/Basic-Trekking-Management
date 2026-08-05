#trying basic flask app
from flask import Flask, render_template
#control folder stores sqlalchemy db info so ...
from control.database import db #db=an object
from control import model
from control.model import user
from control.config import config


app=Flask(__name__)
#gitapp.config['SQLALCHEMY_DATABASE_URI']='sqlite:///database.db' 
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
    return render_template("base.html")

@app.route('/about')
def about():
    return "This is the about page"

if __name__=="__main__":
    app.run(debug=True)