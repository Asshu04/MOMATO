import { useState } from "react";
import {
  Link,
  Navigate,
  useParams,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  Pizza,
  Hamburger,
  Salad,
  Soup,
  IceCreamBowl,
  LayoutGrid,
  Utensils,
  Heart,
  ArrowUpRight,
  ArrowRight,
  Search,
  MapPin,
  ArrowDownUp,
  Plus,
  Minus,
  Trash2,
  Phone,
  ShoppingBag,
  MapPinned,
  Wallet,
  ChevronRight,
  LogOut,
} from "lucide-react";
import { Switch } from "./components/ui/switch";
import {
  Button,
  Form,
  SearchBox,
  Modal,
  Confirm,
  Back,
  Status,
  Empty,
  useApp,
  photo,
  money,
  title,
} from "./ui";

export function Shop({ saved = false }) {
  const { restaurants, foods, categories, area, setArea, me } = useApp();
  const [q, query] = useState(""),
    [cat, filter] = useState(""),
    [onlyOpen, toggle] = useState(false),
    [sort, order] = useState("");
  const key = "momato-saved-" + (me?.id || "local");
  const [favorites, keep] = useState(() =>
    JSON.parse(localStorage.getItem(key) || "[]"),
  );
  function save(id) {
    const list = favorites.includes(id)
      ? favorites.filter((x) => x !== id)
      : [...favorites, id];
    localStorage.setItem(key, JSON.stringify(list));
    keep(list);
  }
  const matches = (x) => x.toLowerCase().includes(q.toLowerCase().trim());
  const cards = restaurants
    .map((r) => {
      const menu = foods.filter(
        (f) => f.restaurant_id === r.id && (!cat || cat === f.category_id),
      );
      return {
        ...r,
        menu,
        price: Math.min(
          ...menu.filter((f) => f.available).map((f) => +f.price),
        ),
      };
    })
    .filter(
      (r) =>
        (!saved || favorites.includes(r.id)) &&
        (!area || r.location === area) &&
        (!onlyOpen || r.available) &&
        (!cat || r.menu.length) &&
        (matches(r.name + " " + r.location) ||
          r.menu.some((f) => matches(f.name + " " + (f.description || "")))),
    );
  if (sort === "price") cards.sort((a, b) => a.price - b.price);
  if (sort === "name") cards.sort((a, b) => a.name.localeCompare(b.name));
  const icons = {
    pizza: Pizza,
    burgers: Hamburger,
    indian: Soup,
    pasta: Salad,
    desserts: IceCreamBowl,
  };
  return (
    <>
      {saved ? (
        <div className="stack">
          <h1>Saved restaurants</h1>
          <p>Favourites on this browser</p>
          <SearchBox
            placeholder="Search saved restaurants"
            value={q}
            onChange={query}
          />
        </div>
      ) : (
        <section className="hero">
          <div className="relative z-10">
            <div className="eyebrow flex gap-2 items-center">
              <span className="w-6 h-0.5 bg-primary" />
              Local kitchens
            </div>
            <h1>
              Good food,
              <br />
              <span>close to home.</span>
            </h1>
            <form
              className="hero-search"
              onSubmit={(e) => {
                e.preventDefault();
                document
                  .getElementById("results")
                  .scrollIntoView({ behavior: "smooth" });
              }}
            >
              <Search className="text-stone-500 shrink-0" size={21} />
              <input
                type="search"
                aria-label="Search restaurants or dishes"
                placeholder="Search restaurants or dishes"
                value={q}
                onChange={(e) => query(e.target.value)}
                className="outline-none min-w-0 grow"
              />
              <Button
                size="icon"
                aria-label="Show results"
                className="rounded-xl size-11"
              >
                <ArrowRight />
              </Button>
            </form>
          </div>
        </section>
      )}
      <div className="flex gap-2.5 overflow-x-auto py-6 md:py-8 no-scroll">
        {[{ name: "All", id: "" }, ...categories].map((c) => {
          const Icon = c.id
            ? icons[c.name.toLowerCase()] || Utensils
            : LayoutGrid;
          return (
            <button
              key={c.id}
              aria-pressed={c.id === cat}
              className="chip"
              onClick={() => filter(c.id)}
            >
              <Icon size={19} />
              {c.name}
            </button>
          );
        })}
      </div>
      <div id="results" className="row mb-5 scroll-mt-4">
        <h2>
          {q || cat
            ? "Search results"
            : area
              ? "Restaurants in " + area
              : "Explore restaurants"}{" "}
          <span className="text-muted-foreground text-base font-medium tracking-normal">
            ({cards.length})
          </span>
        </h2>
        <div className="flex items-center gap-5">
          <label className="inline-flex gap-2 items-center font-medium text-sm">
            <Switch checked={onlyOpen} onCheckedChange={toggle} />
            Open now
          </label>
          <label className="inline-flex gap-2 items-center text-sm font-semibold rounded-full border px-4 py-2 bg-white">
            <ArrowDownUp size={16} />
            <select
              aria-label="Sort restaurants"
              value={sort}
              onChange={(e) => order(e.target.value)}
            >
              <option value="">Sort by</option>
              <option value="price">Lowest price</option>
              <option value="name">Name A–Z</option>
            </select>
          </label>
        </div>
      </div>
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {cards.map((r) => (
          <article key={r.id} className="store group relative">
            <Link to={"/restaurant/" + r.id}>
              <div className="overflow-hidden relative aspect-[1.95]">
                <img
                  alt=""
                  className="cover transition duration-500 group-hover:scale-105"
                  src={photo(r.name)}
                />
                <div className="absolute left-4 top-4">
                  <Status value={r.available ? "open" : "closed"} />
                </div>
              </div>
              <div className="p-5">
                <div className="row">
                  <h3>{r.name}</h3>
                  <ArrowUpRight size={20} />
                </div>
                <p className="mt-1.5 truncate text-sm">
                  {r.menu.map((f) => f.name).join(" · ") || "Menu coming soon"}
                </p>
                <div className="row border-t mt-4 pt-3 text-sm">
                  <span className="flex items-center gap-1">
                    <MapPin size={15} />
                    {r.location}
                  </span>
                  {isFinite(r.price) && (
                    <span>
                      From <b>{money(r.price)}</b>
                    </span>
                  )}
                </div>
              </div>
            </Link>
            <button
              className="absolute right-4 top-4 rounded-full shadow bg-white p-2.5 hover:text-primary"
              aria-label={"Save " + r.name}
              aria-pressed={favorites.includes(r.id)}
              onClick={() => save(r.id)}
            >
              <Heart
                size={18}
                className="in-[[aria-pressed=true]]:text-primary"
                fill={favorites.includes(r.id) ? "#dc431d" : "none"}
              />
            </button>
          </article>
        ))}
      </div>
      {!cards.length && (
        <Empty>
          No restaurants to show.
          <div className="mt-3">
            <Button
              variant="outline"
              onClick={() => {
                filter("");
                query("");
                setArea("");
                toggle(false);
              }}
            >
              Reset filters
            </Button>{" "}
            <Link className="text-primary" to="/">
              Explore all
            </Link>
          </div>
        </Empty>
      )}
    </>
  );
}
export function Menu() {
  const { restaurants, foods, cart, me, act, team, categories, busy } =
      useApp(),
    { id } = useParams(),
    nav = useNavigate();
  const [q, search] = useState("");
  const r = restaurants.find((x) => x.id === +id);
  if (!r) return <Empty>Restaurant not found</Empty>;
  const list = foods.filter(
    (f) =>
      f.restaurant_id === r.id &&
      f.name.toLowerCase().includes(q.trim().toLowerCase()),
  );
  return (
    <>
      <Back />
      <div className="grid md:grid-cols-2 overflow-hidden rounded-3xl bg-stone-900 text-white mb-7">
        <div className="p-7 md:p-10 stack">
          <Status value={r.available ? "open" : "closed"} />
          <h1>{r.name}</h1>
          <div className="flex gap-3 items-center text-sm flex-wrap">
            <MapPin size={17} />
            {r.location}
            <Phone size={16} />
            {r.phone}
          </div>
        </div>
        <img
          src={photo(r.name)}
          className="w-full h-44 md:h-64 object-cover"
          alt=""
        />
      </div>
      <div className="row mb-5">
        <h2>On the menu</h2>
        <SearchBox value={q} onChange={search} placeholder="Find a dish" />
      </div>
      <div className="grid lg:grid-cols-2 gap-5">
        {list.map((f) => (
          <article className="panel flex gap-4 sm:gap-6" key={f.id}>
            <img
              alt=""
              src={photo(f.name)}
              className="w-1/3 rounded-2xl object-cover min-h-36"
            />
            <div className="flex flex-col items-start grow gap-2">
              <div className="eyebrow">
                {categories.find((c) => c.id === f.category_id)?.name || "Menu"}
              </div>
              <h3>{f.name}</h3>
              <p className="text-sm">{f.description}</p>
              <div className="row mt-auto w-full">
                <b>{money(f.price)}</b>
                {!team && (
                  <Button
                    disabled={!r.available || !f.available || busy}
                    onClick={() =>
                      me
                        ? act(
                            "/cart/items",
                            "POST",
                            { food_id: f.id, quantity: 1 },
                            null,
                            "Added to bag",
                          )
                        : nav("/login", {
                            state: { from: "/restaurant/" + id },
                          })
                    }
                  >
                    {f.available && r.available ? "Add +" : "Unavailable"}
                  </Button>
                )}
              </div>
            </div>
          </article>
        ))}
      </div>
      {!list.length && <Empty>No dishes found</Empty>}
      {!!cart?.items.length && (
        <div className="sticky bottom-4 mt-7 flex justify-center">
          <Button asChild size="lg" className="shadow-xl">
            <Link to="/cart">
              <ShoppingBag />
              View bag · {money(cart.total_amount)}
              <ChevronRight />
            </Link>
          </Button>
        </div>
      )}
    </>
  );
}
export function Auth({ register }) {
  const { act, me, team } = useApp(),
    { state } = useLocation();
  if (me)
    return (
      <Navigate
        to={
          team
            ? "/manage"
            : state?.from && !["/login", "/register"].includes(state.from)
              ? state.from
              : "/"
        }
        replace
      />
    );
  return (
    <div className="mx-auto max-w-4xl grid md:grid-cols-2 rounded-3xl bg-white overflow-hidden border mt-6">
      <img src="/margherita.webp" alt="" className="cover hidden md:block" />
      <div className="p-6 md:p-10 stack">
        <Back />
        <h2>{register ? "Create account" : "Welcome back"}</h2>
        <Form
          fields={
            register
              ? ["name", "phone", "email", "password"]
              : ["email", "password"]
          }
          label={register ? "Register" : "Sign in"}
          save={(d) =>
            register
              ? act(
                  "/users/register",
                  "POST",
                  d,
                  "/login",
                  "Account created. Sign in now.",
                )
              : act("/users/login", "POST", d, null, "Signed in")
          }
        />
        {register && (
          <p className="text-sm">
            Use at least 15 characters, up to 72 UTF-8 bytes.
          </p>
        )}
        <Link
          state={state}
          to={register ? "/login" : "/register"}
          className="font-bold text-primary"
        >
          {register ? "Sign in" : "Create a customer account"}
        </Link>
      </div>
    </div>
  );
}
function Address({ item }) {
  const { act } = useApp();
  return (
    <Form
      fields={["address"]}
      label={item ? "Update address" : "Save address"}
      defaults={item}
      save={(d) =>
        act(
          "/addresses" + (item ? "/" + item.id : ""),
          item ? "PUT" : "POST",
          d,
        )
      }
    />
  );
}
export function Profile() {
  const { me, act, addresses } = useApp();
  return (
    <div className="max-w-3xl mx-auto stack">
      <h1>Profile</h1>
      <div className="panel stack">
        <div className="row">
          <h3>{me.email}</h3>
          <Status value={me.role} />
        </div>
        <Form
          defaults={me}
          fields={["name", "phone"]}
          label="Update profile"
          save={(d) => act("/users/me", "PUT", d)}
        />
      </div>
      {addresses && (
        <section className="panel stack">
          <h3>Delivery addresses</h3>
          {addresses.map((a) => (
            <div key={a.id} className="border-b pb-4 stack">
              <Address item={a} />
              <Confirm
                name="Remove this address?"
                description={a.address}
                trigger={
                  <Button variant="outline">
                    <Trash2 />
                    Remove
                  </Button>
                }
                action={() => act("/addresses/" + a.id, "DELETE")}
              />
            </div>
          ))}
          <Address />
        </section>
      )}
      <Button
        variant="outline"
        onClick={() => act("/users/logout", "POST", null, "/", "Signed out")}
      >
        <LogOut />
        Sign out everywhere
      </Button>
    </div>
  );
}
export function Bag({ checkout }) {
  const { cart, act, addresses, restaurants, busy } = useApp();
  const [selected, pick] = useState(null);
  const dest = addresses.find((a) => a.id === selected) || addresses.at(-1);
  if (!cart.items.length)
    return (
      <Empty>
        <h2>Your bag is empty</h2>
        <Button asChild className="mt-5">
          <Link to="/">Explore restaurants</Link>
        </Button>
      </Empty>
    );
  const r = restaurants.find((r) => r.id === cart.items[0].restaurant_id);
  const blocked = cart.items.some((i) => !i.open || !i.available);
  return (
    <>
      <Back to={checkout ? "/cart" : "/"}>
        {checkout ? "Back to bag" : "Explore restaurants"}
      </Back>
      <h1 className="mb-7">{checkout ? "Checkout" : "Your bag"}</h1>
      <div className="grid lg:grid-cols-[1.6fr_1fr] gap-6 items-start">
        <div className="stack">
          <section className="panel">
            <h3>{r?.name}</h3>
            {cart.items.map((i) => {
              const url = "/cart/items/" + i.food_id;
              return (
                <div key={i.food_id} className="row border-t pt-5 mt-5">
                  <div className="flex gap-4 items-center">
                    <img
                      className="size-16 object-cover rounded-xl"
                      src={photo(i.food_name)}
                      alt=""
                    />
                    <div>
                      <b>{i.food_name}</b>
                      <p>
                        {money(i.price)} × {i.quantity}
                      </p>
                      {(!i.open || !i.available) && (
                        <strong className="text-primary">Unavailable</strong>
                      )}
                    </div>
                  </div>
                  {!checkout && (
                    <div className="inline-flex items-center gap-3 border rounded-xl">
                      <Button
                        variant="ghost"
                        size="icon"
                        aria-label="Decrease"
                        disabled={busy}
                        onClick={() =>
                          i.quantity === 1
                            ? act(url, "DELETE")
                            : act(url, "PUT", { quantity: i.quantity - 1 })
                        }
                      >
                        <Minus />
                      </Button>
                      {i.quantity}
                      <Button
                        variant="ghost"
                        size="icon"
                        aria-label="Increase"
                        disabled={busy || i.quantity >= 99}
                        onClick={() =>
                          act(url, "PUT", { quantity: i.quantity + 1 })
                        }
                      >
                        <Plus />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        aria-label="Remove"
                        onClick={() => act(url, "DELETE")}
                      >
                        <Trash2 />
                      </Button>
                    </div>
                  )}
                  <b>{money(i.item_total)}</b>
                </div>
              );
            })}
          </section>
          {!checkout ? (
            <div className="row">
              <Link
                className="text-primary font-bold"
                to={"/restaurant/" + r?.id}
              >
                + Add more dishes
              </Link>
              <Confirm
                name="Clear your bag?"
                description="All items will be removed."
                trigger={<Button variant="outline">Clear bag</Button>}
                action={() => act("/cart", "DELETE")}
              />
            </div>
          ) : (
            <section className="panel stack">
              <h3 className="flex gap-2">
                <MapPinned />
                Deliver to
              </h3>
              {addresses.map((a) => (
                <label className="option" key={a.id}>
                  <input
                    type="radio"
                    name="destination"
                    checked={dest?.id === a.id}
                    onChange={() => pick(a.id)}
                  />
                  {a.address}
                </label>
              ))}
              <Address />
            </section>
          )}
        </div>
        <aside className="panel stack">
          <h3>Bill details</h3>
          {["subtotal", "delivery", "tax", "total_amount"].map((k) => (
            <div
              key={k}
              className={
                "row " +
                (k === "total_amount" ? "border-t pt-4 text-lg font-bold" : "")
              }
            >
              {title(k)}
              <b>{money(cart[k])}</b>
            </div>
          ))}
          {blocked ? (
            <p>Remove unavailable items from your bag to continue.</p>
          ) : checkout ? (
            <form
              className="stack"
              onSubmit={(e) => {
                e.preventDefault();
                if (dest)
                  act(
                    "/orders",
                    "POST",
                    {
                      address_id: dest.id,
                      expected_total: cart.total_amount,
                      method: new FormData(e.currentTarget).get("method"),
                    },
                    (o) => "/orders/" + o.id,
                    "Order placed",
                  );
              }}
            >
              <h3 className="flex items-center gap-2">
                <Wallet />
                Payment
              </h3>
              <label className="option">
                <input type="radio" name="method" value="cod" defaultChecked />
                Cash on delivery
              </label>
              <label className="option">
                <input type="radio" name="method" value="mock" />
                Simulated online payment
              </label>
              <Button size="lg" disabled={!dest || busy}>
                Place order · {money(cart.total_amount)}
              </Button>
              {!dest && <p>Save an address to continue.</p>}
            </form>
          ) : (
            <Button size="lg" asChild>
              <Link to="/checkout">
                Checkout
                <ArrowRight />
              </Link>
            </Button>
          )}
        </aside>
      </div>
    </>
  );
}
