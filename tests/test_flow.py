import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert

from backend.database import engine
from backend.main import app

from backend.model import User
from backend.security import hash_password, verify_password

t = TestClient(app)
password = "test-password-fixture"


def call(verb, path, token="", code=200, **body):
    r = t.request(
        verb,
        path,
        headers={"Authorization": "Bearer " + token} if token else {},
        json=body or None,
    )
    assert r.status_code == code, (path, r.text)
    return r.json()


def login(name):
    return call("POST", "/users/login", email=name + "@test.com", password=password)[
        "access_token"
    ]


@pytest.fixture(scope="module")
def shop():
    with engine.begin() as c:
        c.execute(
            insert(User).values(
                name="admin",
                email="admin@test.com",
                password=hash_password(password),
                phone="1111111111",
                role="admin",
            )
        )
    a = login("admin")
    for n in (1, 2):
        call(
            "POST",
            "/restaurants",
            a,
            201,
            name="Kitchen " + str(n),
            location="City",
            phone="1234567890",
        )
        call(
            "POST",
            "/admin/staff",
            a,
            201,
            name="staff",
            email=f"s{n}@test.com",
            phone=str(n) + "000000000",
            restaurant_id=n,
            password=password,
        )
        call(
            "POST",
            "/users/register",
            "",
            201,
            name="User",
            email=f"c{n}@test.com",
            phone=str(n) + "222222222",
            password=password,
        )
        call("POST", "/foods", a, 201, name="Pizza", price="100.25", restaurant_id=n)
    u = login("c1")
    call("POST", "/addresses", u, 201, address="123 North Street")
    return a, login("s1"), login("s2"), u, login("c2")


def test_guards(shop):
    a, s, b, u, v = shop
    call("GET", "/cart", "", 401)
    call("GET", "/cart", a, 403)
    call("GET", "/admin/users", u, 403)
    call("PUT", "/foods/2", s, 403, price=99)
    call("POST", "/users/login", "", 401, email="c1@test.com", password="wrong")
    call(
        "POST",
        "/users/register",
        "",
        422,
        role="admin",
        email="abc@test.com",
        name="a",
        phone="9999999999",
        password=password,
    )
    assert not verify_password("a", "bad")
    assert "password" not in call("GET", "/users/me", u)
    call("DELETE", "/addresses/1", v, 404)


@pytest.mark.parametrize(
    "method,end,expected",
    [
        ("cod", "delivered", "paid"),
        ("mock", "cancelled", "refunded"),
        ("cod", "rejected", "void"),
    ],
)
def test_lifecycle(shop, method, end, expected):
    a, s, b, u, v = shop
    call("POST", "/cart/items", u, 422, food_id=1, quantity=0)
    call("POST", "/cart/items", u, 201, food_id=1, quantity=1)
    call("POST", "/cart/items", u, 409, food_id=2, quantity=1)
    assert call("PUT", "/cart/items/1", u, quantity=2)["total_amount"] == 230.5
    call("POST", "/orders", u, 409, address_id=1, method=method, expected_total=1)
    o = call("POST", "/orders", u, 201, address_id=1, method=method)
    assert o["total_amount"] == 230.5 and not call("GET", "/cart", u)["items"]
    path = "/orders/" + str(o["id"])
    staff = "/staff" + path + "/status"
    call("GET", path, v, 404)
    assert not call("GET", "/staff/orders", b)
    call("PATCH", staff, b, 404, status="accepted")
    call("PATCH", staff, s, 409, status="delivered")
    if end == "cancelled":
        call("POST", path + "/cancel", u)
    else:
        for stage in (
            ["rejected"]
            if end == "rejected"
            else [
                "accepted",
                "preparing",
                "ready_for_pickup",
                "out_for_delivery",
                "delivered",
            ]
        ):
            call("PATCH", staff, s, status=stage)
    call("POST", path + "/cancel", u, 409)
    assert call("GET", path, u)["payment"]["status"] == expected


def test_menu(shop):
    a, s, b, u, v = shop
    id = call("POST", "/foods", s, 201, name="Soup", restaurant_id=1, price=80)["id"]
    call("PUT", f"/foods/{id}", s, available=False)
    call("POST", "/cart/items", u, 409, food_id=id, quantity=1)
    call("DELETE", f"/foods/{id}", s)
    call("GET", f"/foods/{id}", s, 404)


def test_sessions(shop):
    a, s, b, u, v = shop
    call("POST", "/users/logout", v)
    call("GET", "/users/me", v, 401)
    token = login("c2")
    id = call("GET", "/users/me", token)["id"]
    call("PATCH", f"/admin/users/{id}", a, active=False)
    call("GET", "/users/me", token, 401)
    call("PATCH", f"/admin/users/{id}", a, active=True)
    call("GET", "/users/me", token, 401)


def test_prices_and_categories(shop):
    a, s, b, u, v = shop
    cid = call("POST", "/categories", a, 201, name="Lunch")["id"]
    call("PUT", "/foods/1", s, category_id=cid)
    assert len(call("GET", f"/foods?q=pizz&category_id={cid}")) == 1
    call("PUT", "/admin/settings", a, delivery=10, tax_percent=5)
    assert (
        call("POST", "/cart/items", u, 201, food_id=1, quantity=1)["total_amount"]
        == 115.26
    )
    assert not call("DELETE", "/cart", u)["items"]
    call("PUT", "/admin/settings", a, delivery=30, tax_percent=0)
    call("PUT", "/foods/1", s, category_id=None)
    call("DELETE", f"/categories/{cid}", a)


def test_snapshot_and_rollback(shop):
    from sqlalchemy import event

    a, s, b, u, v = shop
    call("POST", "/cart/items", u, 201, food_id=1, quantity=1)
    before = call("GET", "/orders", u)

    def fail_payment(conn, cursor, statement, parameters, context, executemany):
        if statement.startswith("INSERT INTO payments"):
            raise RuntimeError("simulated payment failure")

    event.listen(engine, "before_cursor_execute", fail_payment)
    try:
        with pytest.raises(RuntimeError, match="simulated payment failure"):
            call("POST", "/orders", u, 201, address_id=1, method="mock")
    finally:
        event.remove(engine, "before_cursor_execute", fail_payment)
    assert call("GET", "/orders", u) == before
    assert call("GET", "/cart", u)["items"]
    order = call("POST", "/orders", u, 201, address_id=1, method="mock")
    call("PUT", "/foods/1", s, name="Changed", price=200)
    saved = call("GET", "/orders/" + str(order["id"]), u)
    assert saved["items"][0]["food_name"] == "Pizza"
    assert saved["items"][0]["unit_price"] == 100.25
    call("PUT", "/foods/1", s, name="Pizza", price=100.25)


def test_postgres():
    from sqlalchemy import inspect
    from backend.database import Base

    assert engine.dialect.name == "postgresql"
    assert set(Base.metadata.tables) <= set(inspect(engine).get_table_names())


def test_concurrent_checkout(shop):
    from concurrent.futures import ThreadPoolExecutor

    user = shop[3]
    call("POST", "/cart/items", user, 201, food_id=1, quantity=1)

    def place(_):
        return t.post(
            "/orders",
            headers={"Authorization": "Bearer " + user},
            json={"address_id": 1, "method": "cod"},
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(place, range(2))) == [201, 400]


def test_profile_and_address(shop):
    u = shop[3]
    call("PUT", "/users/me", u, name="Updated customer", phone="8000000001")
    assert call("GET", "/users/me", u)["name"] == "Updated customer"
    aid = call("POST", "/addresses", u, 201, address="Another test street")["id"]
    call("PUT", f"/addresses/{aid}", u, address="Changed street 10")
    assert any(
        x["address"] == "Changed street 10" for x in call("GET", "/addresses", u)
    )
    call("DELETE", f"/addresses/{aid}", u)
    assert all(x["id"] != aid for x in call("GET", "/addresses", u))


def test_admin_and_kitchen(shop):
    a, s, b, u, v = shop
    assert call("GET", "/health")["status"] == "ok"
    assert call("GET", "/")["message"]
    assert call("GET", "/admin/settings", a)["delivery"] == 30
    assert call("GET", "/staff/dashboard", a)["customers"] == 2
    assert "customers" not in call("GET", "/staff/dashboard", s)
    call("GET", "/admin/payments", s, 403)
    assert isinstance(call("GET", "/admin/payments", a), list)
    assert len(call("GET", "/admin/users", a)) == 5
    assert call("GET", "/foods/1")["price"] == 100.25
    label = call("POST", "/categories", a, 201, name="Quick meals")["id"]
    call("PUT", f"/categories/{label}", a, name="Quick bites")
    assert any(x["name"] == "Quick bites" for x in call("GET", "/categories"))
    call("DELETE", f"/categories/{label}", a)
    rid = call(
        "POST",
        "/restaurants",
        a,
        201,
        name="Sample",
        location="Patia",
        phone="7000000000",
    )["id"]
    call("PUT", f"/restaurants/{rid}", a, name="Star Cafe")
    assert call("GET", "/restaurants?q=star")[0]["id"] == rid
    call("DELETE", f"/restaurants/{rid}", a)
    assert not call("GET", f"/restaurants/{rid}")["available"]
    call("POST", "/cart/items", u, 201, food_id=1, quantity=1)
    assert call("DELETE", "/cart/items/1", u)["items"] == []


def test_prefixed_login_limit():
    client = TestClient(app, root_path="/api", client=("test-limit", 50001))
    for _ in range(20):
        assert client.post("/users/login", json={}).status_code == 422
    assert client.post("/users/login", json={}).status_code == 429
