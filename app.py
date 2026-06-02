import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 'sqlite:///ecommerce.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    stock = db.Column(db.Integer, default=0)
    order_items = db.relationship('OrderItem', back_populates='product')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'stock': self.stock,
        }


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='pending')
    total = db.Column(db.Float, default=0.0)
    items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'status': self.status,
            'total': self.total,
            'items': [item.to_dict() for item in self.items],
        }


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)

    order = db.relationship('Order', back_populates='items')
    product = db.relationship('Product', back_populates='order_items')

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
        }


def validate_product_data(data):
    if not data:
        return 'Request body must be valid JSON'
    if not isinstance(data.get('name'), str) or not data['name'].strip():
        return 'Product name is required and must be a non-empty string'
    price = data.get('price')
    if price is None or not isinstance(price, (int, float)) or price <= 0:
        return 'Product price is required and must be a positive number'
    return None


def validate_order_data(data):
    if not data:
        return 'Request body must be valid JSON'
    if not isinstance(data.get('customer_name'), str) or not data['customer_name'].strip():
        return 'Customer name is required and must be a non-empty string'
    return None


@app.route('/')
def home():
    return jsonify({'message': 'E-Commerce API', 'version': '1.0.0'})


@app.route('/products/search', methods=['GET'])
def search_products():
    q = request.args.get('q', '')
    if not q:
        products = Product.query.all()
    else:
        products = Product.query.filter(
            db.or_(
                Product.name.ilike(f'%{q}%'),
                Product.description.ilike(f'%{q}%')
            )
        ).all()
    return jsonify([p.to_dict() for p in products])


@app.route('/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])


@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())


@app.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    error = validate_product_data(data)
    if error:
        return jsonify({'error': error}), 400
    product = Product(
        name=data['name'],
        price=data['price'],
        description=data.get('description', ''),
        stock=data.get('stock', 0),
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201


@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    if data is None:
        return jsonify({'error': 'Request body must be valid JSON'}), 400
    if 'name' in data:
        if not isinstance(data['name'], str) or not data['name'].strip():
            return jsonify({'error': 'Product name must be a non-empty string'}), 400
        product.name = data['name']
    if 'price' in data:
        price = data['price']
        if not isinstance(price, (int, float)) or price <= 0:
            return jsonify({'error': 'Product price must be a positive number'}), 400
        product.price = price
    product.description = data.get('description', product.description)
    product.stock = data.get('stock', product.stock)
    db.session.commit()
    return jsonify(product.to_dict())


@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'}), 200


@app.route('/orders', methods=['GET'])
def get_orders():
    orders = Order.query.all()
    return jsonify([o.to_dict() for o in orders])


@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get_or_404(order_id)
    return jsonify(order.to_dict())


@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    error = validate_order_data(data)
    if error:
        return jsonify({'error': error}), 400
    order = Order(
        customer_name=data['customer_name'],
        total=data.get('total', 0.0),
        status='pending',
    )
    db.session.add(order)
    db.session.commit()
    return jsonify(order.to_dict()), 201


@app.route('/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    if data is None:
        return jsonify({'error': 'Request body must be valid JSON'}), 400
    if 'customer_name' in data:
        if not isinstance(data['customer_name'], str) or not data['customer_name'].strip():
            return jsonify({'error': 'Customer name must be a non-empty string'}), 400
        order.customer_name = data['customer_name']
    order.status = data.get('status', order.status)
    order.total = data.get('total', order.total)
    db.session.commit()
    return jsonify(order.to_dict())


@app.route('/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    return jsonify({'message': 'Order deleted'}), 200


@app.route('/orders/<int:order_id>/items', methods=['POST'])
def add_order_item(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body must be valid JSON'}), 400

    product_id = data.get('product_id')
    if not product_id:
        return jsonify({'error': 'product_id is required'}), 400

    quantity = data.get('quantity', 1)
    if not isinstance(quantity, int) or quantity < 1:
        return jsonify({'error': 'quantity must be a positive integer'}), 400

    product = Product.query.get_or_404(product_id)
    unit_price = product.price
    item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        quantity=quantity,
        unit_price=unit_price,
    )
    db.session.add(item)
    order.total += unit_price * quantity
    db.session.commit()
    return jsonify(item.to_dict()), 201


@app.errorhandler(400)
def handle_bad_request(e):
    return jsonify({'error': 'Bad request', 'message': str(e)}), 400


@app.errorhandler(404)
def handle_not_found(e):
    return jsonify({'error': 'Not found', 'message': 'The requested URL was not found on the server'}), 404


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
