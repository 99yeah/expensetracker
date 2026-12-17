from flask import Flask, jsonify, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = 'expenses.db'

# get connection to the database
def dbconnect():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# initialize the database
def dbinit():
    conn = dbconnect()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            expenseID INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            position INTEGER DEFAULT 0
        ) 
    ''')
    conn.close()

# home page    
@app.route('/')
def index():
    conn = dbconnect()
    loadexpense = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()
    return render_template('index.html', expenses=loadexpense)

# add task
@app.route('/add', methods=('GET', 'POST'))
def add_task():
    if request.method == 'POST':
            description = request.form['description']
            category = request.form['category']
            amounthtml = request.form['amount']
            if description and category and amounthtml:
                amount = float(amounthtml)
                conn = dbconnect()
                conn.execute('INSERT INTO expenses (description, category, amount) VALUES (?, ?, ?)', (description, category, amount))
                conn.commit()
                conn.close()
    return render_template('add_task.html')

# search
@app.route('/search', methods=('GET', 'POST'))
def search_task():
    expenses = []
    if request.method == 'POST':
        keyword = request.form['keyword']
        conn = dbconnect()
        expenses = conn.execute("SELECT * FROM expenses WHERE description LIKE ? OR category LIKE ?", (f"%{keyword}%", f"%{keyword}%")).fetchall()
        conn.close()
    return render_template('search.html', expenses=expenses)

# delete
@app.route('/delete/<int:expenseID>')
def delete_task(expenseID):
    conn = dbconnect()
    conn.execute('DELETE FROM expenses WHERE expenseID = ?', (expenseID,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# export
@app.route('/export')
def export_tasks():
    conn = dbconnect()
    expenses = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()
    expensetotal = 0    
    
    with open('expenses.txt', 'w', encoding="utf-8-sig") as file:
        for expense in expenses:
            amount = float(expense['amount'])
            file.write(f"{expense['expenseID']}. {expense['description']} ({expense['category']}) -- ₱{expense['amount']}\n")
            expensetotal = expensetotal + amount
        file.write(f"Total: ₱{expensetotal:.2f}\n")
    return redirect(url_for('index'))

# initialize database and run app
if __name__ == '__main__':
    dbinit()
    app.run(debug=True, host='0.0.0.0', port=5001)