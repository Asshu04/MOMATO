import { useEffect, useState, useRef, lazy, Suspense } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Link,
  NavLink,
  Routes,
  Route,
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  ShoppingBag,
  MapPin,
  ChevronDown,
  Heart,
  UserRound,
  ReceiptText,
  LayoutDashboard,
  LoaderCircle,
  Compass,
} from "lucide-react";
import { api } from "./api";
import { Context, useApp, Button } from "./ui";
import { Shop, Menu, Auth, Bag, Profile } from "./Shop";
import { Orders } from "./Orders";
import "./style.css";
const Dashboard = lazy(() => import("./Dashboard"));
function Header() {
  const { me, team, cart, restaurants, area, setArea } = useApp();
  const location = useLocation();
  return (
    <header className="border-b bg-white">
      <nav className="wrap flex items-center gap-4 md:gap-7 flex-wrap py-4">
        <Link to="/" className="logo">
          momato
        </Link>
        {!team && ["/", "/saved"].includes(location.pathname) && (
          <label className="flex items-center gap-1.5 text-sm font-bold relative sm:border-l sm:pl-6">
            <MapPin size={18} className="text-primary" />
            <span className="truncate max-w-40">{area || "Bhubaneswar"}</span>
            <ChevronDown size={15} />
            <select
              aria-label="Filter restaurants by area"
              className="absolute inset-0 opacity-0 w-full"
              value={area}
              onChange={(e) => setArea(e.target.value)}
            >
              <option value="">Bhubaneswar</option>
              {[...new Set(restaurants.map((r) => r.location))].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
        )}
        <div className="navlinks ml-auto flex items-center justify-between gap-3 sm:gap-6">
          <NavLink to="/">
            <Compass />
            Explore
          </NavLink>
          {team ? (
            <NavLink to="/manage">
              <LayoutDashboard />
              Dashboard
            </NavLink>
          ) : (
            <NavLink to="/saved">
              <Heart />
              Saved
            </NavLink>
          )}
          {me && (
            <NavLink to="/orders">
              <ReceiptText />
              Orders
            </NavLink>
          )}
          {!team && (
            <NavLink to="/cart">
              <ShoppingBag />
              Bag ({cart?.items.reduce((n, i) => n + i.quantity, 0) || 0})
            </NavLink>
          )}
          {me ? (
            <NavLink to="/profile">
              <UserRound />
              Profile
            </NavLink>
          ) : (
            <Button asChild className="rounded-full px-5">
              <Link state={{ from: location.pathname }} to="/login">
                Sign in
              </Link>
            </Button>
          )}
        </div>
      </nav>
    </header>
  );
}
function App() {
  const [state, set] = useState(null),
    [msg, tell] = useState(""),
    [busy, wait] = useState(false),
    [area, setArea] = useState("");
  const generation = useRef(0),
    timer = useRef(),
    pending = useRef(false),
    nav = useNavigate(),
    { pathname } = useLocation();
  function notify(text) {
    clearTimeout(timer.current);
    tell(text);
    timer.current = setTimeout(() => tell(""), 4500);
  }
  async function load() {
    const id = ++generation.current;
    const me = sessionStorage.token ? await api("/users/me") : null;
    let endpoints = {
      restaurants: "/restaurants",
      foods: "/foods",
      categories: "/categories",
    };
    if (me?.role === "customer")
      Object.assign(endpoints, {
        cart: "/cart",
        addresses: "/addresses",
        orders: "/orders",
      });
    else if (me) {
      Object.assign(endpoints, {
        orders: "/staff/orders",
        stats: "/staff/dashboard",
      });
      if (me.role === "admin")
        Object.assign(endpoints, {
          users: "/admin/users",
          settings: "/admin/settings",
          payments: "/admin/payments",
        });
    }
    const entries = await Promise.all(
      Object.entries(endpoints).map(async ([k, url]) => [k, await api(url)]),
    );
    if (id === generation.current) set({ me, ...Object.fromEntries(entries) });
  }
  async function refresh() {
    try {
      await load();
    } catch (e) {
      notify(e.message);
      if (!sessionStorage.token) {
        if (state?.me) nav("/login");
        set(null);
        load().catch((e) => notify(e.message));
      }
    }
  }
  useEffect(() => {
    refresh();
  }, []);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  useEffect(() => {
    if (!state?.me) return;
    const t = setInterval(() => {
      if (!document.hidden && !pending.current) refresh();
    }, 15000);
    return () => clearInterval(t);
  }, [state?.me?.id]);
  async function act(url, verb = "POST", data, go, success = "Changes saved") {
    if (pending.current) return false;
    pending.current = true;
    wait(true);
    try {
      let r = await api(url, verb, data);
      if (r.access_token) sessionStorage.token = r.access_token;
      if (url === "/users/logout") {
        sessionStorage.removeItem("token");
        set(null);
      }
      notify(success);
      await refresh();
      if (go) nav(typeof go === "function" ? go(r) : go);
      return true;
    } catch (e) {
      await refresh();
      notify(e.message);
      return false;
    } finally {
      pending.current = false;
      wait(false);
    }
  }
  if (!state)
    return (
      <div className="grid place-items-center py-32 gap-4">
        <span className="logo">momato</span>
        {msg || <LoaderCircle className="animate-spin" />}
        <Button variant="outline" onClick={refresh}>
          Retry
        </Button>
      </div>
    );
  const { me, cart } = state,
    admin = me?.role === "admin",
    team = admin || me?.role === "restaurant_staff";
  const signin = <Navigate replace to="/login" state={{ from: pathname }} />;
  return (
    <Context.Provider
      value={{
        ...state,
        admin,
        team,
        area,
        setArea,
        act,
        busy,
        refresh,
        notify,
      }}
    >
      <Header />
      {msg && (
        <aside
          role="status"
          className="fixed z-[100] bottom-5 left-1/2 -translate-x-1/2 bg-stone-900 text-white rounded-xl shadow-xl px-5 py-3 w-max max-w-[94%]"
        >
          {msg}
        </aside>
      )}
      <main className="wrap py-6 md:py-8 min-h-[80vh]">
        <Suspense fallback={<LoaderCircle className="animate-spin" />}>
          <Routes>
            <Route path="/" element={<Shop />} />
            <Route path="/saved" element={<Shop saved />} />
            <Route path="/restaurant/:id" element={<Menu />} />
            <Route path="/login" element={<Auth />} />
            <Route path="/register" element={<Auth register />} />
            <Route path="/profile" element={me ? <Profile /> : signin} />
            <Route
              path="/cart"
              element={
                cart ? <Bag /> : team ? <Navigate to="/manage" /> : signin
              }
            />
            <Route
              path="/checkout"
              element={
                cart ? (
                  <Bag checkout />
                ) : team ? (
                  <Navigate to="/manage" />
                ) : (
                  signin
                )
              }
            />
            <Route path="/orders" element={me ? <Orders /> : signin} />
            <Route path="/orders/:id" element={me ? <Orders /> : signin} />
            <Route
              path="/manage/*"
              element={team ? <Dashboard /> : me ? <Navigate to="/" /> : signin}
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
      <footer className="wrap mt-10 py-7 border-t flex items-center justify-between text-sm text-muted-foreground">
        <Link to="/" className="logo text-2xl">
          momato
        </Link>
        Food delivery · Bhubaneswar
      </footer>
    </Context.Provider>
  );
}
createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
);
