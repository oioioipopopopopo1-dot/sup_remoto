from app import create_app

def test_home_page():
    app = create_app()
    client = app.test_client()
    response = client.get('/')
    assert response.status_code == 200
    assert b'Welcome to the Flask API' in response.data

def test_some_route():
    app = create_app()
    client = app.test_client()
    response = client.get('/some-route')
    assert response.status_code == 200
    assert b'Some response data' in response.data

def test_not_found():
    app = create_app()
    client = app.test_client()
    response = client.get('/non-existent-route')
    assert response.status_code == 404