from models import Task, User

def test_user_registration_and_duplicate_check(client, db_session):
    """Verify successful registration and rejection of duplicate usernames."""
    res = client.post('/api/register', json={'username': 'alice', 'password': 'Password123!'})
    assert res.status_code == 201
    assert User.query.filter_by(username='alice').count() == 1

    dup = client.post('/api/register', json={'username': 'alice', 'password': 'Password123!'})
    assert dup.status_code == 409

def test_user_login_success_and_failure(client, db_session):
    """Verify valid login succeeds and invalid password returns 401."""
    client.post('/api/register', json={'username': 'bob', 'password': 'SecretPassword1'})

    bad = client.post('/api/login', json={'username': 'bob', 'password': 'WrongPassword'})
    assert bad.status_code == 401

    ok = client.post('/api/login', json={'username': 'bob', 'password': 'SecretPassword1'})
    assert ok.status_code == 200

def test_tasks_crud_endpoints_and_rollback_isolation(client, db_session):
    """Verify Create, Read, Update, Delete endpoints and confirm prior tests rolled back."""
    # Confirm users created in earlier tests ('alice', 'bob') were rolled back
    assert User.query.count() == 0

    client.post('/api/register', json={'username': 'charlie', 'password': 'StrongPassword1'})
    client.post('/api/login', json={'username': 'charlie', 'password': 'StrongPassword1'})

    # CREATE (POST)
    create_res = client.post('/api/tasks', json={'title': 'Write pytest suite'})
    assert create_res.status_code == 201
    task_id = create_res.get_json()['task']['id']

    # READ (GET)
    list_res = client.get('/api/tasks')
    assert list_res.status_code == 200
    assert len(list_res.get_json()['tasks']) == 1

    # UPDATE (PUT)
    put_res = client.put(f'/api/tasks/{task_id}', json={'title': 'Completed pytest suite', 'completed': True})
    assert put_res.status_code == 200
    assert put_res.get_json()['task']['completed'] is True

    # DELETE
    del_res = client.delete(f'/api/tasks/{task_id}')
    assert del_res.status_code == 200
    assert Task.query.count() == 0
