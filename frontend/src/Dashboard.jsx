import { useState } from "react";
import { NavLink, useParams, Link } from "react-router-dom";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import {
  LayoutDashboard,
  Store,
  Users,
  ChefHat,
  Utensils,
  IndianRupee,
  Settings2,
  ReceiptText,
  WalletCards,
  ArrowRight,
  Plus,
  Pencil,
  Trash2,
  RefreshCw,
  ShieldCheck,
  ClipboardList,
} from "lucide-react";
import {
  Button,
  Form,
  Modal,
  Status,
  SearchBox,
  Empty,
  Confirm,
  money,
  date,
  useApp,
  photo,
  title,
} from "./ui";
import { Order, Orders, active } from "./Orders";
import { Switch } from "./components/ui/switch";

const links = [
  ["", "Overview", LayoutDashboard],
  ["orders", "Orders", ReceiptText],
  ["menu", "Manage menu", Utensils],
  ["restaurants", "Restaurants", Store],
  ["people", "Users & staff", Users],
  ["payments", "Payments", WalletCards],
  ["settings", "Categories & charges", Settings2],
];
export default function Dashboard() {
  const { admin, restaurants, me, refresh } = useApp(),
    kitchen = restaurants.find((r) => r.id === me.restaurant_id);
  const tabs = admin ? links : links.slice(0, 3);
  return <Workspace {...{ admin, kitchen, tabs, refresh }} />;
}
function Workspace({ admin, kitchen, tabs, refresh }) {
  const path = useParams()["*"];
  const [page, label] = tabs.find((t) => t[0] === path) || tabs[0];
  return (
    <div className="grid lg:grid-cols-[218px_minmax(0,1fr)] gap-6">
      <aside className="side">
        <div className="hidden lg:grid gap-3 pb-6 mb-4 border-b border-white/15">
          {admin ? <ShieldCheck /> : <ChefHat />}
          <h3>{admin ? "Administration" : kitchen?.name}</h3>
          <div className="text-sm text-white/70">
            {admin
              ? "Platform management"
              : kitchen?.location + " · " + kitchen?.phone}
          </div>
          {kitchen && <Status value={kitchen.available ? "open" : "closed"} />}
        </div>
        {tabs.map(([p, n, Icon]) => (
          <NavLink
            className={"side-link " + (page === p ? "selected" : "")}
            key={p}
            to={"/manage" + (p ? "/" + p : "")}
          >
            <Icon size={18} />
            {n}
          </NavLink>
        ))}
      </aside>
      <div className="stack min-w-0">
        <div className="row">
          <div>
            <div className="eyebrow mb-2">
              {admin ? "Administration" : kitchen?.name}
            </div>
            <h1 className="text-4xl">{label}</h1>
          </div>
          {page !== "orders" && (
            <Button variant="outline" onClick={refresh}>
              <RefreshCw />
              Refresh
            </Button>
          )}
        </div>
        {page === "orders" ? (
          <Orders embedded />
        ) : page === "settings" ? (
          <Settings />
        ) : page ? (
          <Records key={page} page={page} />
        ) : (
          <Overview />
        )}
      </div>
    </div>
  );
}
function Overview() {
  const { stats, orders, admin } = useApp();
  const queue = orders.filter(active);
  const metrics = [
    ["Orders", stats.orders, ClipboardList],
    ["Delivered sales", money(stats.revenue), IndianRupee],
    ...(admin
      ? [
          ["Customers", stats.customers, Users],
          ["Restaurants", stats.restaurants, Store],
        ]
      : [["In progress", queue.length, ChefHat]]),
  ];
  const days = Array.from({ length: 7 }, (_, i) => {
    const day = new Date();
    day.setDate(day.getDate() - 6 + i);
    return {
      day: day.toLocaleDateString("en-IN", { weekday: "short" }),
      sales: orders
        .filter(
          (o) =>
            o.status === "delivered" &&
            new Date(o.created_at).toDateString() === day.toDateString(),
        )
        .reduce((n, o) => n + Number(o.total_amount), 0),
    };
  });
  const list = (
    <div className="stack">
      <div className="row">
        <h2>{admin ? "Latest orders" : "Kitchen queue"}</h2>
        <Button asChild variant="outline">
          <Link to="/manage/orders">
            All orders
            <ArrowRight />
          </Link>
        </Button>
      </div>
      {(admin ? orders.slice(0, 4) : queue).map((o) => (
        <Order key={o.id} o={o} />
      ))}
      {!(admin ? orders : queue).length && (
        <Empty>
          {admin ? "No orders yet" : "All caught up. No active orders."}
        </Empty>
      )}
    </div>
  );
  return (
    <>
      <div
        className={
          "grid gap-3 grid-cols-2 " +
          (admin ? "xl:grid-cols-4" : "sm:grid-cols-3")
        }
      >
        {metrics.map(([name, val, Icon]) => (
          <div className="panel" key={name}>
            <div className="row text-stone-600 text-sm font-medium">
              {name}
              <Icon size={18} className="text-primary" />
            </div>
            <h2 className="mt-3">{val}</h2>
          </div>
        ))}
      </div>
      {!admin && list}
      {!admin && orders.some((o) => !active(o)) && (
        <div className="stack">
          <h3>Recently closed</h3>
          {orders
            .filter((o) => !active(o))
            .slice(0, 2)
            .map((o) => (
              <Order key={o.id} o={o} />
            ))}
        </div>
      )}
      <div className="panel">
        <h3>Delivered sales</h3>
        <p className="text-sm mb-6">Last 7 days · grouped by order date</p>
        <div className="h-52">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={days}>
              <CartesianGrid vertical={false} strokeDasharray="3 3" />
              <XAxis
                dataKey="day"
                tickLine={false}
                axisLine={false}
                fontSize={12}
              />
              <YAxis
                width={50}
                tickLine={false}
                axisLine={false}
                fontSize={12}
                tickFormatter={money}
              />
              <Tooltip
                formatter={(v) => money(v)}
                cursor={{ fill: "#fff1e8" }}
              />
              <Bar
                isAnimationActive={false}
                dataKey="sales"
                fill="#ef572a"
                radius={[7, 7, 0, 0]}
                maxBarSize={42}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      {admin && list}
    </>
  );
}
function Editor({ page, item, trigger }) {
  const { act, categories, restaurants, me, admin } = useApp();
  const info = {
    restaurants: ["restaurant", "/restaurants", ["name", "location", "phone"]],
    menu: ["dish", "/foods", ["name", "description", "price"]],
    people: [
      "staff member",
      "/admin/staff",
      ["name", "email", "phone", "password"],
    ],
    categories: ["category", "/categories", ["name"]],
  };
  const [noun, url, fields] = info[page],
    label = (item ? "Edit " : "Add ") + noun;
  return (
    <Modal
      name={label}
      description={
        item
          ? "Update the saved details."
          : "Enter details for the new " + noun + "."
      }
      trigger={
        trigger || (
          <Button>
            {item ? <Pencil /> : <Plus />}
            {label}
          </Button>
        )
      }
    >
      {(close) => (
        <Form
          fields={fields}
          label={item ? "Save changes" : label}
          defaults={item}
          close={close}
          save={(d) =>
            act(
              url + (item ? "/" + item.id : ""),
              item ? "PUT" : "POST",
              page === "menu"
                ? { ...d, category_id: d.category_id || null }
                : d,
            )
          }
        >
          {!item && ["menu", "people"].includes(page) && (
            <label className="field">
              Restaurant
              <select name="restaurant_id" required>
                {restaurants
                  .filter((r) => admin || r.id === me.restaurant_id)
                  .map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name}
                    </option>
                  ))}
              </select>
            </label>
          )}
          {page === "menu" && (
            <label className="field">
              Category
              <select name="category_id" defaultValue={item?.category_id || ""}>
                <option value="">Uncategorised</option>
                {categories.map((c) => (
                  <option value={c.id} key={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
          )}
        </Form>
      )}
    </Modal>
  );
}
function Records({ page }) {
  const { foods, restaurants, users, payments, admin, me, act, busy } =
    useApp();
  const [q, search] = useState(""),
    [sort, setSort] = useState("newest");
  const data = {
    people: users,
    payments,
    restaurants,
    menu: foods.filter((f) => admin || me.restaurant_id === f.restaurant_id),
  }[page];
  const kitchen = (i) =>
    restaurants.find((r) => r.id === i.restaurant_id)?.name;
  const list = data
    .filter((i) =>
      (Object.values(i).join(" ") + " " + (kitchen(i) || ""))
        .toLowerCase()
        .includes(q.toLowerCase()),
    )
    .sort((a, b) =>
      sort === "newest"
        ? b.id - a.id
        : sort === "name"
          ? a.name.localeCompare(b.name)
          : a.id - b.id,
    );
  return (
    <>
      <div className="row">
        <SearchBox placeholder="Search records" value={q} onChange={search} />
        <select
          className="select"
          aria-label="Sort records"
          value={sort}
          onChange={(e) => setSort(e.target.value)}
        >
          <option value="newest">Newest first</option>
          <option value="oldest">Oldest first</option>
          {page !== "payments" && <option value="name">Name A–Z</option>}
        </select>
        {page !== "payments" && <Editor page={page} />}
      </div>
      {!list.length ? (
        <Empty>No matching records</Empty>
      ) : (
        <div className="bg-white border rounded-2xl divide-y">
          {list.map((i) => (
            <div className="row p-4" key={i.id}>
              {page === "payments" ? (
                <>
                  <div className="min-w-0">
                    <Link to={"/orders/" + i.order_id} className="font-bold">
                      Order #{i.order_id}
                    </Link>
                    <p className="text-xs">
                      {date(i.created_at)} · {i.reference}
                    </p>
                  </div>
                  <div className="inline-flex items-center gap-3">
                    <b>{money(i.amount)}</b>
                    {i.method.toUpperCase()}
                    <Status value={i.status} />
                  </div>
                </>
              ) : page === "people" ? (
                <>
                  <div>
                    <b>{i.name}</b>
                    <p className="text-sm">
                      {i.email} · {title(i.role)} {kitchen(i)}
                    </p>
                  </div>
                  <div className="flex items-center flex-wrap gap-2">
                    <Status value={i.active ? "active" : "suspended"} />
                    {i.role === "restaurant_staff" && (
                      <Modal
                        name="Assign restaurant"
                        description="This will sign the staff member out."
                        trigger={<Button variant="outline">Assign</Button>}
                      >
                        {(close) => (
                          <Form
                            label="Assign"
                            close={close}
                            save={(d) =>
                              act("/admin/users/" + i.id, "PATCH", d)
                            }
                          >
                            <label className="field">
                              Restaurant
                              <select
                                name="restaurant_id"
                                defaultValue={i.restaurant_id}
                              >
                                {restaurants.map((r) => (
                                  <option key={r.id} value={r.id}>
                                    {r.name}
                                  </option>
                                ))}
                              </select>
                            </label>
                          </Form>
                        )}
                      </Modal>
                    )}
                    {i.role !== "admin" && (
                      <Confirm
                        name={
                          (i.active ? "Suspend " : "Activate ") + i.name + "?"
                        }
                        description="This change invalidates existing sessions."
                        trigger={
                          <Button variant="outline">
                            {i.active ? "Suspend" : "Activate"}
                          </Button>
                        }
                        action={() =>
                          act("/admin/users/" + i.id, "PATCH", {
                            active: !i.active,
                          })
                        }
                      />
                    )}
                  </div>
                </>
              ) : (
                <>
                  <div className="flex gap-3 items-center">
                    <img
                      className="size-14 rounded-xl object-cover"
                      alt=""
                      src={photo(i.name)}
                    />
                    <div>
                      <b>{i.name}</b>
                      <p className="text-sm">
                        {page === "menu"
                          ? money(i.price) + " · " + kitchen(i)
                          : i.location + " · " + i.phone}
                      </p>
                    </div>
                  </div>
                  <div className="inline-flex items-center gap-3">
                    <label className="text-sm flex items-center gap-2">
                      <Switch
                        disabled={busy}
                        checked={i.available}
                        onCheckedChange={(available) =>
                          act(
                            (page === "menu" ? "/foods/" : "/restaurants/") +
                              i.id,
                            "PUT",
                            { available },
                          )
                        }
                      />
                      {i.available ? "Available" : "Unavailable"}
                    </label>
                    <Editor
                      page={page}
                      item={i}
                      trigger={
                        <Button
                          variant="outline"
                          aria-label={"Edit " + i.name}
                          size="icon"
                        >
                          <Pencil />
                        </Button>
                      }
                    />
                    {page === "menu" && <Remove path="/foods/" item={i} />}
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </>
  );
}
function Remove({ path, item }) {
  const { act } = useApp();
  return (
    <Confirm
      name={"Delete " + item.name + "?"}
      description="Linked records may prevent deletion."
      trigger={
        <Button
          size="icon"
          variant="outline"
          aria-label={"Delete " + item.name}
        >
          <Trash2 />
        </Button>
      }
      action={() => act(path + item.id, "DELETE")}
    />
  );
}
function Settings() {
  const { categories, settings, act } = useApp();
  return (
    <>
      <section className="panel stack">
        <h3>Checkout charges</h3>
        <Form
          defaults={settings}
          label="Save charges"
          fields={["delivery", "tax_percent"]}
          save={(d) => act("/admin/settings", "PUT", d)}
        />
      </section>
      <section className="panel stack">
        <div className="row">
          <h3>Categories</h3>
          <Editor page="categories" />
        </div>
        {categories.map((c) => (
          <div className="row border-t pt-4" key={c.id}>
            <b>{c.name}</b>
            <div className="flex gap-2">
              <Editor
                page="categories"
                item={c}
                trigger={
                  <Button
                    variant="outline"
                    size="icon"
                    aria-label={"Rename " + c.name}
                  >
                    <Pencil />
                  </Button>
                }
              />
              <Remove path="/categories/" item={c} />
            </div>
          </div>
        ))}
      </section>
    </>
  );
}
