import os
from flask import Flask, render_template, redirect, url_for, request, session
import sqlite3
import hashlib
from datetime import datetime

app = Flask(__name__)

app.secret_key = "my_key"
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
conn = sqlite3.connect('prj.db')
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS prj(
                id INTEGER PRIMARY KEY Autoincrement,
                user_id INTEGER,
                ename TEXT NOT NULL,
                weight TEXT NOT NULL,
                reps TEXT NOT NULL,
                sets TEXT NOT NULL
)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS users(
               user_id INTEGER PRIMARY KEY Autoincrement,
               username TEXT NOT NULL UNIQUE,
               password_hash TEXT NOT NULL,
               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
@app.route('/')
def index():
    return render_template('index.html')
@app.route('/signup' , methods=['GET','POST'])
def signup():
    if request.method == 'GET':
        return render_template('signup.html')
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        rpassword = request.form['rpassword']
        if password != rpassword:
            return "Passwords do not match!"
        hashed_password = hash_password(password)
        conn = sqlite3.connect('prj.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES(?,?)", (username,hashed_password))
            conn.commit()
            
            cursor.execute("SELECT user_id FROM users WHERE username=?",(username,))
            new_user = cursor.fetchone()
        
            session['user'] = new_user['user_id']
            return redirect(url_for('nav'))
        except:
            return "Username already exists"
        finally:
            conn.close()
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        login_hash = hash_password(password)
        conn = sqlite3.connect('prj.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username=? AND password_hash = ?", (username,login_hash))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user'] = user['user_id']
            return redirect(url_for('nav'))
        else:
            return "Invalid username or password"
@app.route('/nav')
def nav():
    if  'user'in session:
        user_id= session['user']
        conn = sqlite3.connect('prj.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT username FROM users WHERE user_id=?",(user_id,))
        user_record = cursor.fetchone()
        conn.close()
        return render_template('nav.html', username = user_record['username'])
    return redirect(url_for('index'))
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'GET':
        return render_template('registration.html')
    if request.method == 'POST':
        user_id = session.get('user')
        ename = request.form['ename']
        weight = request.form['weight']
        reps = request.form['reps']
        set = request.form['set']
        if not ename or not weight or not reps or not set:
            return "Error: Can't save empty form"
    conn = sqlite3.connect('prj.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO prj (user_id,ename,weight,reps,sets) VALUES(?,?,?,?,?)",
                   (user_id,ename,weight,reps,set))
    conn.commit()
    conn.close()
    return redirect(url_for('info'))
@app.route('/info')
def info():
    user_id = session.get('user')
    conn = sqlite3.connect('prj.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT*FROM prj WHERE user_id=?",(user_id,))
    allpeople = cursor.fetchall()
    conn.close()
    now = datetime.now()
    date_string = now.strftime("%d/%m/%Y %H:%M")
    return render_template('info.html', info=allpeople, current = date_string)
@app.route("/edit/<int:id>",methods=['GET','POST'])
def edit(id):
    conn = sqlite3.connect("prj.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    if request.method == 'POST':
        ename = request.form['ename']
        weight = request.form['weight']
        reps = request.form['reps']
        set = request.form['set']
        cursor.execute("UPDATE prj SET ename=?,weight=?,reps=?,sets=? WHERE id=?",(ename,weight,reps,set,id))
        conn.commit()
        conn.close()
        return redirect(url_for('info'))

    cursor.execute("SELECT*FROM prj  WHERE id=?",(id,))
    user = cursor.fetchone()
    conn.commit()
    conn.close()
    return render_template('edit.html', entry=user)
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect('prj.db')
    cursor =conn.cursor()
    cursor.execute("DELETE FROM prj WHERE id=?",(id,))
    conn.commit()
    conn.close()
    return redirect(url_for('info'))
@app.route("/reset_password", methods=['GET','POST'])
def reset():
    if request.method == 'GET':
        return render_template('reset_password.html')
    if request.method == 'POST':
        username = request.form['username']
        newpassword = request.form['npassword']
        confirmpassword = request.form['cpassword']
        if newpassword!= confirmpassword:
            return "Passwords do not match! Try again"
        hashed_password = hash_password(newpassword)
        conn = sqlite3.connect('prj.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username=?",(username,))
        user = cursor.fetchone()
        if user:
            cursor.execute("UPDATE users SET password_hash=? WHERE username=?",(hashed_password,username))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        else:
            conn.close()
            return "Username not found"
@app.route('/logout')
def logout():
    return redirect(url_for('index'))


    


if __name__ == "__main__":
    app.run(debug=True)
