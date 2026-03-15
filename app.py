from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

DATA_FILE = 'data.json'
HISTORY_FILE = 'history.json'


def load_data():
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        else:
            return {'stock': 0, 'balance': 0.0}
    except (json.JSONDecodeError, IOError):
        return {'stock': 0, 'balance': 0.0}


def save_data(data):
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except IOError:
        return False


def load_history():
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        else:
            return []
    except (json.JSONDecodeError, IOError):
        return []


def save_history(history):
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=4)
        return True
    except IOError:
        return False


def add_to_history(transaction_type, product, quantity, unit_price, total):
    history = load_history()
    
    new_entry = {
        'datetime': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'type': transaction_type,
        'product': product,
        'quantity': quantity,
        'unit_price': unit_price,
        'total': total
    }
    
    history.append(new_entry)
    return save_history(history)


@app.route('/')
def index():
    data = load_data()
    return render_template('index.html', 
                           stock=data['stock'], 
                           balance=data['balance'])


@app.route('/purchase', methods=['GET', 'POST'])
def purchase():
    if request.method == 'POST':
        try:
            product_name = request.form.get('product_name', '').strip()
            unit_price = request.form.get('unit_price', '')
            quantity = request.form.get('quantity', '')
            
            if not product_name:
                flash('Error: Product name is required.', 'error')
                return redirect(url_for('purchase'))
            
            try:
                unit_price = float(unit_price)
                if unit_price <= 0:
                    flash('Error: Unit price must be greater than 0.', 'error')
                    return redirect(url_for('purchase'))
            except ValueError:
                flash('Error: Unit price must be a valid number.', 'error')
                return redirect(url_for('purchase'))
            
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    flash('Error: Quantity must be greater than 0.', 'error')
                    return redirect(url_for('purchase'))
            except ValueError:
                flash('Error: Quantity must be a valid whole number.', 'error')
                return redirect(url_for('purchase'))
            
            total_cost = unit_price * quantity
            data = load_data()
            
            if data['balance'] < total_cost:
                flash(f'Error: Insufficient balance. You need ${total_cost:.2f} but only have ${data["balance"]:.2f}.', 'error')
                return redirect(url_for('purchase'))
            
            data['stock'] += quantity
            data['balance'] -= total_cost
            
            if save_data(data):
                add_to_history('Purchase', product_name, quantity, unit_price, total_cost)
                flash(f'Success! Purchased {quantity} x {product_name} for ${total_cost:.2f}.', 'success')
            else:
                flash('Error: Could not save data. Please try again.', 'error')
            
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f'Error: An unexpected error occurred: {str(e)}', 'error')
            return redirect(url_for('purchase'))
    
    return render_template('purchase.html')


@app.route('/sale', methods=['GET', 'POST'])
def sale():
    if request.method == 'POST':
        try:
            product_name = request.form.get('product_name', '').strip()
            unit_price = request.form.get('unit_price', '')
            quantity = request.form.get('quantity', '')
            
            if not product_name:
                flash('Error: Product name is required.', 'error')
                return redirect(url_for('sale'))
            
            try:
                unit_price = float(unit_price)
                if unit_price <= 0:
                    flash('Error: Unit price must be greater than 0.', 'error')
                    return redirect(url_for('sale'))
            except ValueError:
                flash('Error: Unit price must be a valid number.', 'error')
                return redirect(url_for('sale'))
            
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    flash('Error: Quantity must be greater than 0.', 'error')
                    return redirect(url_for('sale'))
            except ValueError:
                flash('Error: Quantity must be a valid whole number.', 'error')
                return redirect(url_for('sale'))
            
            total_revenue = unit_price * quantity
            data = load_data()
            
            if data['stock'] < quantity:
                flash(f'Error: Insufficient stock. You have {data["stock"]} units but trying to sell {quantity}.', 'error')
                return redirect(url_for('sale'))
            
            data['stock'] -= quantity
            data['balance'] += total_revenue
            
            if save_data(data):
                add_to_history('Sale', product_name, quantity, unit_price, total_revenue)
                flash(f'Success! Sold {quantity} x {product_name} for ${total_revenue:.2f}.', 'success')
            else:
                flash('Error: Could not save data. Please try again.', 'error')
            
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f'Error: An unexpected error occurred: {str(e)}', 'error')
            return redirect(url_for('sale'))
    
    return render_template('sale.html')


@app.route('/balance_change', methods=['GET', 'POST'])
def balance_change():
    if request.method == 'POST':
        try:
            operation_type = request.form.get('operation_type', '')
            amount = request.form.get('amount', '')
            
            if operation_type not in ['add', 'subtract']:
                flash('Error: Please select a valid operation type.', 'error')
                return redirect(url_for('balance_change'))
            
            try:
                amount = float(amount)
                if amount <= 0:
                    flash('Error: Amount must be greater than 0.', 'error')
                    return redirect(url_for('balance_change'))
            except ValueError:
                flash('Error: Amount must be a valid number.', 'error')
                return redirect(url_for('balance_change'))
            
            data = load_data()
            
            if operation_type == 'add':
                data['balance'] += amount
                operation_display = 'Add'
            else:
                if data['balance'] < amount:
                    flash(f'Error: Insufficient balance. You have ${data["balance"]:.2f} but trying to subtract ${amount:.2f}.', 'error')
                    return redirect(url_for('balance_change'))
                data['balance'] -= amount
                operation_display = 'Subtract'
            
            if save_data(data):
                add_to_history('Balance Change', 'N/A', 'N/A', operation_display, amount)
                flash(f'Success! {operation_display}ed ${amount:.2f} to balance.', 'success')
            else:
                flash('Error: Could not save data. Please try again.', 'error')
            
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f'Error: An unexpected error occurred: {str(e)}', 'error')
            return redirect(url_for('balance_change'))
    
    return render_template('balance_change.html')


@app.route('/history/')
@app.route('/history/<int:line_from>/<int:line_to>/')
def history(line_from=None, line_to=None):
    all_history = load_history()
    
    if line_from is None and line_to is None:
        filtered_history = all_history
        showing_range = False
    else:
        try:
            if line_from < 0:
                line_from = 0
            if line_to > len(all_history):
                line_to = len(all_history)
            if line_from > line_to:
                line_from, line_to = line_to, line_from
            
            filtered_history = all_history[line_from:line_to]
            showing_range = True
        except Exception:
            filtered_history = all_history
            showing_range = False
    
    return render_template('history.html', 
                           history=filtered_history,
                           total_entries=len(all_history),
                           showing_range=showing_range,
                           line_from=line_from,
                           line_to=line_to)


@app.route('/history/filter', methods=['POST'])
def history_filter():
    try:
        line_from = request.form.get('line_from', '')
        line_to = request.form.get('line_to', '')
        
        if not line_from and not line_to:
            return redirect(url_for('history'))
        
        try:
            line_from = int(line_from) if line_from else 0
            line_to = int(line_to) if line_to else None
        except ValueError:
            flash('Error: Line numbers must be valid integers.', 'error')
            return redirect(url_for('history'))
        
        if line_to is None:
            all_history = load_history()
            line_to = len(all_history)
        
        return redirect(url_for('history', line_from=line_from, line_to=line_to))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('history'))


if __name__ == '__main__':
    if not os.path.exists(DATA_FILE):
        save_data({'stock': 100, 'balance': 10000.0})
    
    if not os.path.exists(HISTORY_FILE):
        save_history([])
    
    app.run(debug=True)
