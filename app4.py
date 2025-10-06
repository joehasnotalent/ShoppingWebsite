from flask import Flask, render_template, request, session, flash, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Email, Regexp
from flask_bootstrap import Bootstrap
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Integer, Float, cast

app = Flask(__name__)
bootstrap = Bootstrap(app)
app.config['SECRET_KEY'] = "7Fna8zdWIY"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.sqlite3'
app.config['SESSION_PERMANENT'] = False
db = SQLAlchemy(app)

class Item(db.Model):
    __tablename__ = 'items'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), index=True, unique=True)
    price = db.Column(db.String(16))
    description = db.Column(db.Text)
    carbonfootprint = db.Column(db.String(16))
    image = db.Column(db.String(64))


class OrderForm(FlaskForm):
    order = IntegerField("Enter Quantity: ", validators = [DataRequired(), NumberRange(min=0, max=99)])
    submit = SubmitField("Submit")

class CheckoutForm(FlaskForm):
    name = StringField("Name on Card: ", validators=[DataRequired()])
    address = StringField("Address: ", validators=[DataRequired()])
    email = StringField("Email: ", validators=[DataRequired(), Email()])
    cardNumber = StringField("Card Number: ", validators=[DataRequired(), Regexp(r'^(?:\d{4}[- ]?){3}\d{4}$', message="Card Numbers must be 16 digits long (We don't take Amex - Sorry!!")])
    cardExpiry = StringField("Card Expiry: ", validators=[DataRequired(), Regexp(r'^(0[1-9]|1[0-2])\/\d{2}$', message="Expiry must be in MM/YY format")])
    cardCVV = StringField("Card CVV: ", validators=[DataRequired(), Regexp(r'^\d{3}$', message="CVV must be 3 digits long")])
    submit = SubmitField("Submit")

@app.route('/', methods=['GET', 'POST'])
def galleryPage():
    sortType = request.args.get('sort')
    if sortType == "nameAsc":
        items = Item.query.order_by(Item.name.asc()).all()
    elif sortType == "nameDesc":
        items = Item.query.order_by(Item.name.desc()).all()
    elif sortType == "priceAsc":
        items = Item.query.order_by(cast(Item.price, Float).asc()).all()
    elif sortType == "priceDesc":
        items = Item.query.order_by(cast(Item.price, Float).desc()).all()
    elif sortType == "carbonfootprintAsc": 
        items = Item.query.order_by(cast(Item.carbonfootprint, Integer).asc()).all()
    elif sortType == "carbonfootprintDesc":
        items = Item.query.order_by(cast(Item.carbonfootprint, Integer).desc()).all()
    else:
        items = Item.query.all()

    forms = {item.id: OrderForm(prefix=str(item.id)) for item in items}
    print(forms)
    if 'basket' not in session:
        print("New session", flush=True)
        session['basket'] = []
    
    return render_template('index.html', items = items, forms=forms)

@app.route('/add_to_basket/<int:item_id>', methods=['POST'])
def add_to_basket(item_id):
    form = OrderForm(prefix=str(item_id))
    if form.validate() and form.submit.data:
        quantity = form.order.data
        item = Item.query.get(item_id)
        basket = session.get('basket', [])

        if not isinstance(basket, list):
            basket = []

        if quantity > 1:
            basket.append(f"{quantity} {item.name}s")
        else:
            basket.append(f"{quantity} {item.name}")

        session['basket'] = basket
        flash("Item added to basket!")
    else:
        flash("Invalid input - Item not added.")
    return redirect(url_for('galleryPage'))

@app.route('/item/<int:itemID>', methods=['GET', 'POST'])
def singleProductPage(itemID):
    items = Item.query.all()
    form = OrderForm()
    if form.validate_on_submit():
        if form.order.data == 1:
            session['basket'] += [str(form.order.data) + " " + items[itemID].name]
        elif form.order.data > 1:
            session['basket'] += [str(form.order.data) + " " + items[itemID].name + "s"]
        return render_template('SingleItemOrder.html', item = items[itemID], order = form.order.data)
    else:
        return render_template('SingleItem.html', item = items[itemID], form = form, basket = session['basket'])
    
@app.route('/basket')
def basketPage():
    items = Item.query.all()
    basket = session.get('basket', [])
    basketGroupings = {}
    basketItems = []
    for item in basket:
        itemParts = item.split(" ", 1)
        quantity = itemParts[0]
        itemName = itemParts[1].rstrip('s')

        if itemName in basketGroupings:
            basketGroupings[itemName] += int(quantity)
        else:
            basketGroupings[itemName] = int(quantity)
        
    for name, quantity in basketGroupings.items():
            item = Item.query.filter_by(name=name).first()
            if item:
                basketItems.append({
                    'id': item.id,
                    'name': name,
                    'quantity': quantity,
                    'price': float(item.price),
                })
            

    return render_template('Basket.html', items = items, basket = basketItems)

@app.route('/remove_from_basket/<int:item_id>', methods=['POST'])
def remove_from_basket(item_id):
    item = Item.query.get(item_id)
    basket = session.get('basket', [])

    newBasket = []
    for line in basket:
        if item.name not in line:
            newBasket.append(line)
    
    session['basket'] = newBasket
    flash(f"{item.name} removed from basket!")
        
    return redirect(url_for('basketPage'))

@app.route('/clear_basket', methods=['POST'])
def clear_basket():
    session['basket'] = []
    flash("Basket cleared!")
    return redirect(url_for('basketPage'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    form = CheckoutForm()
    if form.validate_on_submit():
        session['basket'] = []
        flash("Checkout successful!")
        return render_template('checkoutSuccess.html', form=form)
    return render_template('checkout.html', form=form)
     
if __name__ == '__main__':
    app.run(debug=True, port=5050)
