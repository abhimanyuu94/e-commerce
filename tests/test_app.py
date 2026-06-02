import pytest
from app import app, db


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
