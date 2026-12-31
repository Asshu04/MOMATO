# MOMATO frontend · Phase 2

This folder replaces only the frontend in the PostgreSQL edition. The existing Dockerfile builds the Vite bundle and Nginx forwards /api to FastAPI. No database conversion, sample data, new secret or backend changes are required.

## Install on Windows

Keep the project running. In File Explorer, extract the archive to a temporary location. Inside MOMATO FINAL, rename the old frontend folder to frontend-backup. Copy the new frontend folder alongside backend and compose.yaml. Confirm that frontend/package.json exists directly under frontend. Open PowerShell at MOMATO FINAL.

```powershell
docker compose up -d --build --no-deps nginx
Invoke-RestMethod http://localhost:8081/api/health
```

Reload http://localhost:8081 with Ctrl+F5. Existing accounts and orders remain in PostgreSQL. If the build fails, keep the logs. To revert, move the new folder aside, rename frontend-backup to frontend and repeat the Nginx command. Move backups outside the project before committing.

## Design and data

- Tailwind CSS v4, shadcn/ui New York components, Lucide icons, DM Sans and Bricolage Grotesque. The Recharts dashboard is loaded on demand.
- Explore supports category and area filtering, search, open status and price sorting. Saved restaurants are local to this browser and account. Guest saves stay separate. Area filters use existing restaurant locations, without geolocation or serviceability checks.
- Menu and bag use API prices. Checkout reuses saved addresses and sends expected_total. The API handles all authorization, prices, cancellation and payment states.
- The kitchen queue shows active orders first, followed by recent closures. Administrators can manage restaurants, users, staff, dishes, categories and fees, and inspect payment records.
- Charts use delivered totals grouped by the order creation date in the viewer's timezone. Sales include charges and simulated transactions. Data refreshes roughly every 15 seconds in visible signed-in tabs. Payments remain simulated or cash on delivery.
- The pizza hero is generated artwork. Original local JPGs are illustrative. Unknown dish names use a generic illustration. No rating, ETA, dietary or upload fields have been added.

## Verification

The main browser scenario covers registration, checkout, full delivery, admin visibility, customer status refresh and a deep-link reload. Additional mobile checks cover saved restaurants, filters, administration navigation, adding a restaurant and staff dish creation on an isolated database. The Docker image must be rebuilt locally. For local source development run npm ci and npm run dev with the API available on port 8000. Run npm run build for the production bundle.
