import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Check, RefreshCw, Package, MapPin } from "lucide-react";
import {
  Button,
  Status,
  Confirm,
  SearchBox,
  Empty,
  Back,
  useApp,
  money,
  title,
  date,
} from "./ui";
import { Tabs, TabsList, TabsTrigger } from "./components/ui/tabs";
const steps = [
  "placed",
  "accepted",
  "preparing",
  "ready_for_pickup",
  "out_for_delivery",
  "delivered",
];
const aliases = { confirmed: "accepted", ready: "ready_for_pickup" };
export const active = (o) =>
  !["cancelled", "rejected", "delivered"].includes(o.status);
export function Order({ o }) {
  const { team, act, busy } = useApp(),
    p = o.payment;
  const status = aliases[o.status] || o.status,
    idx = steps.indexOf(status);
  const move = (status) =>
    act(
      "/staff/orders/" + o.id + "/status",
      "PATCH",
      { status },
      null,
      "Order updated",
    );
  return (
    <section className="panel stack">
      <div className="row">
        <div className="flex items-center gap-3">
          <div className="icon">
            <Package />
          </div>
          <div>
            <Link
              className="font-bold text-lg hover:text-primary"
              to={"/orders/" + o.id}
            >
              Order #{o.id}
            </Link>
            <p className="text-xs">{date(o.created_at)}</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <small>
            <Status value={status} />
          </small>
          <strong>{money(o.total_amount)}</strong>
        </div>
      </div>
      <div className="border-y py-3 grid gap-2">
        {o.items.map((i) => (
          <div className="row text-sm" key={i.id}>
            <span>
              {i.quantity} × {i.food_name}
            </span>
            <span>{money(i.subtotal)}</span>
          </div>
        ))}
      </div>
      {!team && idx >= 0 && (
        <ol className="grid sm:grid-cols-6 gap-2">
          {steps.map((s, i) => (
            <li
              key={s}
              className={
                "flex sm:flex-col items-center gap-2 text-xs font-semibold text-center " +
                (i <= idx ? "text-emerald-800" : "text-stone-500")
              }
            >
              <span
                className={
                  "rounded-full size-6 grid place-items-center " +
                  (i <= idx ? "bg-emerald-100" : "bg-stone-100")
                }
              >
                {i <= idx ? <Check size={14} /> : i + 1}
              </span>
              {title(s)}
            </li>
          ))}
        </ol>
      )}
      {p && (
        <details className="text-sm">
          <summary className="cursor-pointer font-bold">
            {p.method.toUpperCase()} · {p.status}
          </summary>
          <div className="stack mt-3 bg-stone-50 p-4 rounded-xl">
            <span className="inline-flex gap-2">
              <MapPin size={16} />
              {p.destination}
            </span>
            <p>
              Delivery {money(p.delivery)} · Tax {money(p.tax)}
            </p>
            <p>Reference {p.reference}</p>
          </div>
        </details>
      )}
      {team && active(o) && idx >= 0 && (
        <div className="row">
          <Button
            aria-label={steps[idx + 1].replaceAll("_", " ")}
            disabled={busy}
            onClick={() => move(steps[idx + 1])}
          >
            {
              [
                "Accept order",
                "Start preparing",
                "Ready for pickup",
                "Out for delivery",
                "Mark delivered",
              ][idx]
            }
          </Button>
          {idx === 0 && (
            <Confirm
              name="Reject order?"
              description="The payment will be voided or refunded."
              action={() => move("rejected")}
              trigger={<Button variant="outline">Reject</Button>}
            />
          )}
        </div>
      )}
      {!team && [0, 1].includes(idx) && (
        <Confirm
          name="Cancel this order?"
          description="Simulated payments will be refunded."
          trigger={<Button variant="outline">Cancel order</Button>}
          action={() => act("/orders/" + o.id + "/cancel")}
        />
      )}
    </section>
  );
}
export function Orders({ embedded = false }) {
  const { orders, refresh } = useApp(),
    { id } = useParams();
  const [tab, set] = useState("all"),
    [q, search] = useState("");
  const list = orders.filter((o) =>
    id
      ? o.id === +id
      : (tab === "all" || active(o) === (tab === "active")) &&
        (
          "#" +
          o.id +
          " " +
          o.status +
          " " +
          o.items.map((x) => x.food_name).join(" ")
        )
          .toLowerCase()
          .includes(q.toLowerCase()),
  );
  return (
    <div className={"stack " + (embedded ? "" : "max-w-4xl mx-auto")}>
      {id && <Back to="/orders">All orders</Back>}
      <div className="row">
        {!embedded && <h1>{id ? "Order details" : "Orders"}</h1>}
        <Button variant="outline" onClick={refresh}>
          <RefreshCw />
          Refresh
        </Button>
      </div>
      {!id && (
        <div className="row">
          <Tabs value={tab} onValueChange={set}>
            <TabsList>
              {["all", "active", "history"].map((x) => (
                <TabsTrigger key={x} value={x}>
                  {title(x)}
                </TabsTrigger>
              ))}
            </TabsList>
          </Tabs>
          <SearchBox placeholder="Search orders" value={q} onChange={search} />
        </div>
      )}
      {list.map((o) => (
        <Order key={o.id} o={o} />
      ))}
      {!list.length && <Empty>No matching orders</Empty>}
    </div>
  );
}
