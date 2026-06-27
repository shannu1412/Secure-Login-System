from flask import Flask, render_template_string, request, redirect, session
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "secretkey"

# Create database
conn = sqlite3.connect("users.db")
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users
             (username TEXT, password TEXT)''')
conn.commit()
conn.close()

# Registration Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        )

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES (?, ?)",
                  (username, hashed_password))
        conn.commit()
        conn.close()

        return redirect('/login')

    return '''
    <h2>Register</h2>
    <form method="post">
        Username:<br>
        <input type="text" name="username"><br><br>
        Password:<br>
        <input type="password" name="password"><br><br>
        <input type="submit" value="Register">
    </form>
    '''

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?",
                  (username,))
        user = c.fetchone()
        conn.close()

        if user and bcrypt.checkpw(
                password.encode('utf-8'),
                user[0]):
            session['user'] = username
            return redirect('/dashboard')

        return "Invalid Username or Password"

    return '''
    <h2>Login</h2>
    <form method="post">
        Username:<br>
        <input type="text" name="username"><br><br>
        Password:<br>
        <input type="password" name="password"><br><br>
        <input type="submit" value="Login">
    </form>
    '''

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        return f'''
        <h2>Welcome {session["user"]}</h2>
        <a href="/logout">Logout</a>
        '''
    return redirect('/login')

# Logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)