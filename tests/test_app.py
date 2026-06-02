import pytest
from app import app, db, OrderItem


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def test_home(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert resp.get_json()['message'] == 'E-Commerce API'


def test_create_product(client):
    resp = client.post('/products', json={
        'name': 'Laptop',
        'price': 999.99,
        'stock': 10,
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['name'] == 'Laptop'
    assert data['price'] == 999.99


def test_get_products(client):
    client.post('/products', json={'name': 'Phone', 'price': 499.99})
    resp = client.get('/products')
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_update_product(client):
    resp = client.post('/products', json={'name': 'Tablet', 'price': 299.99})
    pid = resp.get_json()['id']
    resp = client.put(f'/products/{pid}', json={'price': 249.99})
    assert resp.get_json()['price'] == 249.99


def test_delete_product(client):
    resp = client.post('/products', json={'name': 'Mouse', 'price': 19.99})
    pid = resp.get_json()['id']
    client.delete(f'/products/{pid}')
    resp = client.get('/products')
    assert len(resp.get_json()) == 0


def test_get_nonexistent_product(client):
    resp = client.get('/products/999')
    assert resp.status_code == 404, 'Expected 404 for non-existent product'


def test_create_product_missing_name(client):
    resp = client.post('/products', json={'price': 10.0})
    assert resp.status_code == 400, 'Expected 400 when name is missing'


def test_create_order_missing_customer_name(client):
    resp = client.post('/orders', json={'total': 50.0})
    assert resp.status_code == 400, 'Expected 400 when customer_name is missing'


def test_create_and_get_order(client):
    resp = client.post('/orders', json={
        'customer_name': 'Alice',
        'total': 150.0,
    })
    assert resp.status_code == 201, 'Expected 201 on order creation'
    data = resp.get_json()
    assert data['customer_name'] == 'Alice'
    assert data['status'] == 'pending'
    order_id = data['id']
    resp = client.get(f'/orders/{order_id}')
    assert resp.status_code == 200
    assert resp.get_json()['customer_name'] == 'Alice'


def test_get_products_empty(client):
    resp = client.get('/products')
    assert resp.status_code == 200
    assert resp.get_json() == [], 'Expected empty list when no products exist'


def test_get_products_as_search(client):
    resp = client.post('/products', json={'name': 'Alpha', 'price': 10.0})
    pid1 = resp.get_json()['id']
    resp = client.post('/products', json={'name': 'Beta', 'price': 20.0})
    pid2 = resp.get_json()['id']
    resp = client.get('/products')
    assert resp.status_code == 200
    names = [p['name'] for p in resp.get_json()]
    assert 'Alpha' in names
    assert 'Beta' in names
    assert len(resp.get_json()) == 2


def test_update_nonexistent_product(client):
    resp = client.put('/products/999', json={'price': 10.0})
    assert resp.status_code == 404, 'Expected 404 for updating non-existent product'


def test_delete_nonexistent_product(client):
    resp = client.delete('/products/999')
    assert resp.status_code == 404, 'Expected 404 for deleting non-existent product'


def test_search_products(client):
    client.post('/products', json={'name': 'Laptop', 'price': 999.99, 'description': 'High performance laptop'})
    client.post('/products', json={'name': 'Mouse', 'price': 19.99, 'description': 'Wireless mouse'})
    resp = client.get('/products/search?q=laptop')
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1
    assert resp.get_json()[0]['name'] == 'Laptop'


def test_search_products_empty_query(client):
    client.post('/products', json={'name': 'Keyboard', 'price': 49.99})
    resp = client.get('/products/search?q=')
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_search_products_no_match(client):
    client.post('/products', json={'name': 'Monitor', 'price': 299.99})
    resp = client.get('/products/search?q=xyzzy')
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_search_products_case_insensitive(client):
    client.post('/products', json={'name': 'TABLET', 'price': 199.99})
    resp = client.get('/products/search?q=tablet')
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_order_items_flow(client):
    prod_resp = client.post('/products', json={'name': 'Book', 'price': 12.99})
    product_id = prod_resp.get_json()['id']

    order_resp = client.post('/orders', json={'customer_name': 'Bob'})
    order_id = order_resp.get_json()['id']

    item_resp = client.post(f'/orders/{order_id}/items', json={
        'product_id': product_id,
        'quantity': 3,
    })
    assert item_resp.status_code == 201
    item_data = item_resp.get_json()
    assert item_data['product_id'] == product_id
    assert item_data['quantity'] == 3
    assert item_data['unit_price'] == 12.99
    assert item_data['order_id'] == order_id

    order_resp = client.get(f'/orders/{order_id}')
    assert order_resp.get_json()['total'] == 38.97


def test_add_order_item_no_product_id(client):
    order_resp = client.post('/orders', json={'customer_name': 'Bob'})
    order_id = order_resp.get_json()['id']
    resp = client.post(f'/orders/{order_id}/items', json={'quantity': 1})
    assert resp.status_code == 400


def test_add_order_item_nonexistent_product(client):
    order_resp = client.post('/orders', json={'customer_name': 'Bob'})
    order_id = order_resp.get_json()['id']
    resp = client.post(f'/orders/{order_id}/items', json={'product_id': 999, 'quantity': 1})
    assert resp.status_code == 404


def test_add_order_item_invalid_quantity(client):
    prod_resp = client.post('/products', json={'name': 'Pen', 'price': 1.99})
    product_id = prod_resp.get_json()['id']
    order_resp = client.post('/orders', json={'customer_name': 'Bob'})
    order_id = order_resp.get_json()['id']
    resp = client.post(f'/orders/{order_id}/items', json={'product_id': product_id, 'quantity': -1})
    assert resp.status_code == 400


def test_create_product_invalid_price(client):
    resp = client.post('/products', json={'name': 'Item', 'price': 0})
    assert resp.status_code == 400
    resp = client.post('/products', json={'name': 'Item', 'price': -5})
    assert resp.status_code == 400
    resp = client.post('/products', json={'name': 'Item', 'price': 'free'})
    assert resp.status_code == 400


def test_create_product_empty_name(client):
    resp = client.post('/products', json={'name': '', 'price': 10.0})
    assert resp.status_code == 400


def test_update_product_invalid_price(client):
    resp = client.post('/products', json={'name': 'Gadget', 'price': 50.0})
    pid = resp.get_json()['id']
    resp = client.put(f'/products/{pid}', json={'price': -1})
    assert resp.status_code == 400


def test_update_order_invalid_customer_name(client):
    resp = client.post('/orders', json={'customer_name': 'Alice'})
    oid = resp.get_json()['id']
    resp = client.put(f'/orders/{oid}', json={'customer_name': ''})
    assert resp.status_code == 400


def test_order_to_dict_includes_items(client):
    prod_resp = client.post('/products', json={'name': 'Item A', 'price': 10.0})
    pid = prod_resp.get_json()['id']
    order_resp = client.post('/orders', json={'customer_name': 'Charlie'})
    oid = order_resp.get_json()['id']
    client.post(f'/orders/{oid}/items', json={'product_id': pid, 'quantity': 2})
    resp = client.get(f'/orders/{oid}')
    data = resp.get_json()
    assert 'items' in data
    assert len(data['items']) == 1
    assert data['items'][0]['product_id'] == pid


def test_404_handler(client):
    resp = client.get('/nonexistent')
    assert resp.status_code == 404
    assert resp.get_json()['error'] == 'Not found'


def test_404_get_nonexistent_order(client):
    resp = client.get('/orders/999')
    assert resp.status_code == 404


def test_delete_order_cascades_items(client):
    prod_resp = client.post('/products', json={'name': 'Widget', 'price': 5.0})
    pid = prod_resp.get_json()['id']
    order_resp = client.post('/orders', json={'customer_name': 'Dave'})
    oid = order_resp.get_json()['id']
    client.post(f'/orders/{oid}/items', json={'product_id': pid, 'quantity': 1})
    client.delete(f'/orders/{oid}')
    assert OrderItem.query.count() == 0
