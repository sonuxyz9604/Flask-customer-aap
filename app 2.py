from flask import Flask, render_template_string, request, redirect
import sqlite3

app = Flask(__name__)
DB_PATH = "customers.db"

# Database तयार करणे
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS customers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  phone TEXT,
                  amount REAL,
                  due_date TEXT,
                  status TEXT)''')
    conn.commit()
    conn.close()

init_db()

# Home / Customer List
@app.route("/")
def home():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM customers")
    rows = c.fetchall()
    conn.close()

    html = """
    <h2>Customer List</h2>
    <a href="/add">➕ Add Customer</a><br><br>
    <table border="1" cellpadding="5" cellspacing="0">
        <tr>
            <th>ID</th><th>Name</th><th>Phone</th><th>Amount</th><th>Due Date</th><th>Status</th><th>Action</th>
        </tr>
        {% for row in rows %}
        <tr>
            <td>{{row[0]}}</td>
            <td>{{row[1]}}</td>
            <td>{{row[2]}}</td>
            <td>{{row[3]}}</td>
            <td>{{row[4]}}</td>
            <td>{{row[5]}}</td>
            <td>
                {% if row[5]=='Pending' %}
                    <a href="/paid/{{row[0]}}">Mark Paid</a> |
                {% endif %}
                <a href="/edit/{{row[0]}}">Edit</a> |
                <form method="POST" action="/delete/{{row[0]}}" style="display:inline;">
                    <button type="submit" onclick="return confirm('Are you sure?')">Delete</button>
                </form>
            </td>
        </tr>
        {% endfor %}
    </table>
    """
    return render_template_string(html, rows=rows)

# Add Customer
@app.route("/add", methods=["GET","POST"])
def add_customer():
    if request.method=="POST":
        name = request.form["name"]
        phone = request.form["phone"]
        amount = request.form["amount"]
        due_date = request.form["due_date"]
        status = request.form["status"]
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO customers (name, phone, amount, due_date, status) VALUES (?,?,?,?,?)",
                  (name, phone, amount, due_date, status))
        conn.commit()
        conn.close()
        return redirect("/")
    html = """
    <h2>Add Customer</h2>
    <form method="POST">
        Name: <input type="text" name="name" required><br>
        Phone: <input type="text" name="phone" required><br>
        Amount: <input type="number" step="0.01" name="amount" required><br>
        Due Date: <input type="date" name="due_date" required><br>
        Status: 
        <select name="status">
            <option value="Pending">Pending</option>
            <option value="Paid">Paid</option>
        </select><br>
        <button type="submit">Add</button>
    </form>
    <br><a href="/">⬅️ Back to List</a>
    """
    return render_template_string(html)

# Edit Customer
@app.route("/edit/<int:cid>", methods=["GET","POST"])
def edit_customer(cid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if request.method=="POST":
        name = request.form["name"]
        phone = request.form["phone"]
        amount = request.form["amount"]
        due_date = request.form["due_date"]
        status = request.form["status"]
        c.execute("UPDATE customers SET name=?, phone=?, amount=?, due_date=?, status=? WHERE id=?",
                  (name, phone, amount, due_date, status, cid))
        conn.commit()
        conn.close()
        return redirect("/")
    else:
        c.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = c.fetchone()
        conn.close()
        html="""
        <h2>Edit Customer</h2>
        <form method="POST">
            Name: <input type="text" name="name" value="{{customer[1]}}" required><br>
            Phone: <input type="text" name="phone" value="{{customer[2]}}" required><br>
            Amount: <input type="number" step="0.01" name="amount" value="{{customer[3]}}" required><br>
            Due Date: <input type="date" name="due_date" value="{{customer[4]}}" required><br>
            Status: 
            <select name="status">
                <option value="Pending" {% if customer[5]=='Pending' %}selected{% endif %}>Pending</option>
                <option value="Paid" {% if customer[5]=='Paid' %}selected{% endif %}>Paid</option>
            </select><br>
            <button type="submit">Update</button>
        </form>
        <br><a href="/">⬅️ Back to List</a>
        """
        return render_template_string(html, customer=customer)

# Delete Customer (POST)
@app.route("/delete/<int:cid>", methods=["POST"])
def delete_customer(cid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM customers WHERE id=?", (cid,))
    conn.commit()
    conn.close()
    return redirect("/")

# Mark Paid
@app.route("/paid/<int:cid>")
def mark_paid(cid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE customers SET status='Paid' WHERE id=?", (cid,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)