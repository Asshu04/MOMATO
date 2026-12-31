# API reference

Use http://127.0.0.1:8081/api/docs for interactive requests. The browser uses the /api proxy. Direct API paths below omit that prefix. JSON schemas are in openapi.json. Sign in with email and password. Send the access token as Authorization Bearer on protected calls. Signing out invalidates all sessions of the account.

Public reads include restaurants, foods and categories. Restaurant writes require admin. Food writes require admin or the assigned kitchen. Customer carts, addresses and personal orders require a customer session. Staff endpoints also allow admins. Single-order lookup checks ownership. Admin endpoints are restricted to administrators.

Checkout requires address_id and method (cod or mock). The optional expected_total detects price changes. The server always computes the charge. A mock payment is paid immediately. COD is pending until delivery. Rejection or cancellation refunds a simulated payment or voids pending COD. Payment status follows the order automatically. The admin ledger is read-only.

The standard sequence is placed → accepted → preparing → ready_for_pickup → out_for_delivery → delivered. Rejection is possible from placed. Customers can cancel placed or accepted orders. Old confirmed and ready statuses map to accepted and ready_for_pickup. Checkout now requires a body. Clients must sign in again after upgrade.

Errors use detail. Check 401 for invalid sessions, 403 for roles, 404 for absent or inaccessible resources, 409 for conflicts and 422 for input validation. Login and signup share a 20-request limit per IP per minute.

| Method | Path | Operation |
|---|---|---|
| GET | `/` | Home |
| POST | `/users/register` | Register User |
| POST | `/users/login` | Login User |
| GET | `/users/me` | Get My Profile |
| PUT | `/users/me` | Profile |
| POST | `/users/logout` | Logout |
| GET | `/addresses` | Addresses |
| POST | `/addresses` | Save |
| PUT | `/addresses/{id}` | Edit Address |
| DELETE | `/addresses/{id}` | Remove Address |
| POST | `/restaurants` | Create Restaurant |
| GET | `/restaurants` | Get Restaurants |
| GET | `/restaurants/{restaurant_id}` | Get Restaurant |
| PUT | `/restaurants/{restaurant_id}` | Update Restaurant |
| DELETE | `/restaurants/{restaurant_id}` | Delete Restaurant |
| POST | `/foods` | Create Food |
| GET | `/foods` | Get Foods |
| GET | `/foods/{food_id}` | Get Food |
| PUT | `/foods/{food_id}` | Update Food |
| DELETE | `/foods/{food_id}` | Delete Food |
| GET | `/cart` | Cart |
| DELETE | `/cart` | Remove |
| POST | `/cart/items` | Add |
| PUT | `/cart/items/{food_id}` | Edit |
| DELETE | `/cart/items/{food_id}` | Remove |
| GET | `/staff/dashboard` | Stats |
| GET | `/admin/users` | Users |
| POST | `/admin/staff` | Staff |
| PATCH | `/admin/users/{id}` | Account |
| GET | `/categories` | Categories |
| POST | `/categories` | Create |
| PUT | `/categories/{id}` | Rename |
| DELETE | `/categories/{id}` | Remove |
| GET | `/admin/settings` | Settings |
| PUT | `/admin/settings` | Configure |
| GET | `/admin/payments` | Payments |
| GET | `/orders` | Mine |
| POST | `/orders` | Checkout |
| GET | `/staff/orders` | Kitchen |
| GET | `/orders/{id}` | Order |
| POST | `/orders/{id}/cancel` | Cancel |
| PATCH | `/staff/orders/{id}/status` | Move |
| GET | `/health` | Checks PostgreSQL settings availability |
