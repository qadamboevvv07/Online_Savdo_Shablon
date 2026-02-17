from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = 'amirbek_2009'


def db_query(query, params=(), fetch=False):
    conn = sqlite3.connect('baza.db', check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute(query, params)
    data = cursor.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return data


# Baza ustunlarini tekshirish va yaratish
db_query('''CREATE TABLE IF NOT EXISTS buyumlar 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, nomi TEXT, narxi TEXT, rasm TEXT, kategoriya TEXT)''')
db_query('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, password TEXT)')


@app.route('/')
def index():
    cat = request.args.get('cat')
    sql = 'SELECT * FROM buyumlar WHERE kategoriya = ?' if cat else 'SELECT * FROM buyumlar'
    params = (cat,) if cat else ()
    mahsulotlar = db_query(sql, params, fetch=True)
    return render_template('index.html', kiyimlar=mahsulotlar)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = db_query('SELECT * FROM users WHERE username = ?', (request.form['username'],), fetch=True)
        if user and check_password_hash(user[0][2], request.form['password']):
            session['admin_user'] = request.form['username']
            return redirect('/admin')
        return "Xato!"
    return render_template('login.html')


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'admin_user' not in session: return redirect('/login')

    edit_id = request.args.get('edit')
    edit_item = None
    if edit_id:
        edit_item = db_query('SELECT * FROM buyumlar WHERE id = ?', (edit_id,), fetch=True)[0]

    if request.method == 'POST':
        n, pr, img, cat = request.form['nomi'], request.form['narxi'], request.form['rasm'], request.form['kategoriya']
        if request.form.get('item_id'):
            db_query('UPDATE buyumlar SET nomi=?, narxi=?, rasm=?, kategoriya=? WHERE id=?',
                     (n, pr, img, cat, request.form['item_id']))
        else:
            db_query('INSERT INTO buyumlar (nomi, narxi, rasm, kategoriya) VALUES (?, ?, ?, ?)', (n, pr, img, cat))
        return redirect('/admin')

    items = db_query('SELECT * FROM buyumlar', fetch=True)
    return render_template('admin.html', kiyimlar=items, edit_item=edit_item)


@app.route('/delete/<int:id>')
def delete(id):
    if 'admin_user' in session: db_query('DELETE FROM buyumlar WHERE id = ?', (id,))
    return redirect('/admin')


@app.route('/logout')
def logout():
    session.pop('admin_user', None)
    return redirect('/')


if __name__ == '__main__':
    # Yangi login: Amirbek, Parol: 07082009
    # db_query('INSERT INTO users (username, password) VALUES (?, ?)', ('Amirbek', generate_password_hash('07082009')))
    app.run(debug=True)