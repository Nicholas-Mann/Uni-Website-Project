# ///////////////////////////////////////////////////////////////////////////
# @file: models.py
# @time-created: 2023/02/24
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from app import db, app
from werkzeug.security import generate_password_hash, check_password_hash
# ///////////////////////////////////////////////////////////////////////////


class User(db.Model):
    # __bind_key__ = 'account_service'
    # different attributes of the class
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    isMember = db.Column(db.Boolean, default=False)
    isEmployee = db.Column(db.Boolean, default=False)

    # the function to be called when a user is created
    def __init__(self,
                 name,
                 email,
                 password,
                 phone,
                 isMember=False,
                 isEmployee=False):
        self.name = name
        self.email = email
        self.password = generate_password_hash(password)
        self.phone = phone
        self.isMember = isMember
        self.isEmployee = isEmployee

    # run a given password through the hashing function and see if the resulting
    # hash matches the hashed password of the user
    def verify_password(self, password):
        return check_password_hash(self.password, password)

    # function to add a user to the database and commit to the session
    def add_user(self):
        with app.app_context():
            db.session.add(self)
            db.session.commit()

    # function to delete a user from the database
    def delete_user(self):
        with app.app_context():
            db.session.delete(self)
            db.session.commit()

    # function to update some of the user's details
    def update_user(self,
                    name,
                    phone,
                    email):
        with app.app_context():
            self.name = name
            self.phone = phone
            self.email = email
            db.session.commit()
    
    # function to activate the isMember attribute of the user
    def activate_membership(self):
        with app.app_context():
            self.isMember = True
            db.session.commit()


class Admin(db.Model):
    # attributes of the admin class
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(120), nullable=False)

    # function that is called when an Admin object is created
    def __init__(self,
                 name,
                 email,
                 password):
        self.name = name
        self.email = email
        self.password = generate_password_hash(password)

    # checks a given password to see if it matches the hashed password of the admin
    def verify_password(self, password):
        return check_password_hash(self.password, password)

    # function to add an admin to the database and commit to session
    def add_admin(self):
        db.session.add(self)
        db.session.commit()

    # function to delete an admin account
    def delete_admin(self):
        with app.app_context():
            db.session.delete(self)
            db.session.commit()
