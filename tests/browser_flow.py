import os
import secrets

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    errors = []
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM"), headless=True)

    def page(width=1280):
        tab = browser.new_page(viewport={"width": width, "height": 920})
        tab.set_default_timeout(5000)
        tab.on("pageerror", lambda x: errors.append(str(x)))
        tab.goto(os.getenv("MOMATO_WEB", "http://127.0.0.1:8081/"))
        tab.get_by_text("Crust & Co.", exact=True).wait_for()
        assert tab.evaluate("document.documentElement.scrollWidth<=innerWidth")
        return tab

    def click(t, label):
        t.get_by_text(label, exact=True).first.click()

    def fill(t, **pairs):
        for key, val in pairs.items():
            t.locator(f"[name={key}]").first.fill(val)

    def login(t, email, password):
        fill(t, email=email, password=password)
        t.get_by_role("button", name="Sign in").click()
        t.get_by_text("Profile", exact=True).wait_for()

    t = page()

    t = page(390)
    click(t, "Sign in")
    click(t, "Create a customer account")
    phone = str(secrets.randbelow(9000000000) + 1000000000)
    email = phone + "@example.com"
    password = secrets.token_urlsafe(12)
    fill(t, name="Test", phone=phone, email=email, password=password)
    click(t, "Register")
    t.get_by_text("Welcome back").wait_for()
    login(t, email, password)
    click(t, "Crust & Co.")
    click(t, "Add +")
    click(t, "Bag (1)")
    click(t, "Checkout")
    fill(t, address="Test address 101")
    click(t, "Save address")
    t.get_by_role("button", name="Place order").click()
    t.wait_for_url("**/orders/*")
    oid = t.url.split("/")[-1]
    for role in ("staff", "admin"):
        s = page()
        click(s, "Sign in")
        login(s, role + "@demo.test", os.environ[role.upper() + "_PASSWORD"])
        s.get_by_text("Order #" + oid, exact=True).wait_for()
        if role == "staff":
            card = s.locator("section").filter(
                has=s.get_by_text("Order #" + oid, exact=True)
            )
            for action in (
                "accepted",
                "preparing",
                "ready for pickup",
                "out for delivery",
                "delivered",
            ):
                card.get_by_role("button", name=action, exact=True).click()
            card.locator("small", has_text="delivered").wait_for()
        else:
            click(s, "Users & staff")
            s.get_by_text(email, exact=False).first.wait_for()
    click(t, "Refresh")
    t.get_by_text("delivered", exact=True).wait_for()
    t.get_by_text("COD · paid", exact=True).wait_for()
    t.reload()
    t.get_by_text("Order #" + oid, exact=True).wait_for()
    assert not errors, errors
    print("Browser flow passed")
    browser.close()
