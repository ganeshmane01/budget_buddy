from flask import Flask, render_template, request, redirect, url_for
import csv
import os

app = Flask(__name__)
DATA_FILE = 'data.csv'

def load_transactions():
    transactions = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, newline='') as file:
            reader = csv.DictReader(file)
            transactions = list(reader)
    return transactions


def save_transaction(transaction):
    file_exists = os.path.exists(DATA_FILE)
    with open(DATA_FILE, 'a', newline='') as file:
        fieldnames = ['id', 'type', 'category', 'amount', 'date', 'note']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(transaction)


def delete_transaction(transaction_id):
    transactions = load_transactions()
    transactions = [t for t in transactions if t['id'] != transaction_id]
    with open(DATA_FILE, 'w', newline='') as file:
        fieldnames = ['id', 'type', 'category', 'amount', 'date', 'note']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(transactions)

# this is routes
@app.route('/', methods=['GET'])
def index():
    transactions = load_transactions()
    search_query = request.args.get('search', '').lower()
    if search_query:
        transactions = [
            t for t in transactions
            if search_query in t['type'].lower()
            or search_query in t['category'].lower()
            or search_query in t['amount'].lower()
            or search_query in t['date'].lower()
            or search_query in t['note'].lower()
        ]
    total_income = sum(float(t['amount']) for t in transactions if t['type'] == 'Income')
    total_expense = sum(float(t['amount']) for t in transactions if t['type'] == 'Expense')
    balance = total_income - total_expense

    return render_template(
        'index.html',
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        search_query=search_query
    )


@app.route('/add', methods=['GET', 'POST'])
def add_transaction():
    if request.method == 'POST':
        transaction = {
            'id': str(len(load_transactions()) + 1),
            'type': request.form['type'],
            'category': request.form['category'],
            'amount': request.form['amount'],
            'date': request.form['date'],
            'note': request.form['note']
        }
        save_transaction(transaction)
        return redirect(url_for('index'))
    return render_template('add.html')


@app.route('/delete/<transaction_id>')
def delete(transaction_id):
    delete_transaction(transaction_id)
    return redirect(url_for('index'))

@app.route('/edit/<transaction_id>', methods=['GET', 'POST'])
def edit(transaction_id):
    transactions = load_transactions()
    transaction = next((t for t in transactions if t['id'] == transaction_id), None)

    if not transaction:
        return "Transaction not found", 404

    if request.method == 'POST':
        transaction['type'] = request.form['type']
        transaction['category'] = request.form['category']
        transaction['amount'] = request.form['amount']
        transaction['date'] = request.form['date']
        transaction['note'] = request.form['note']
        with open(DATA_FILE, 'w', newline='') as file:
            fieldnames = ['id', 'type', 'category', 'amount', 'date', 'note']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)

        return redirect(url_for('index'))

    return render_template('edit.html', transaction=transaction)

if __name__ == '__main__':
    app.run(debug=True)
