import { createContext, useContext, useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogTrigger,
} from "./components/ui/dialog";
import { Button } from "./components/ui/button";
import { Badge } from "./components/ui/badge";
import { Input } from "./components/ui/input";
import { Search, Inbox, ArrowLeft } from "lucide-react";
import { Link } from "react-router-dom";
export { Button, Input, Badge };
export const Context = createContext(null);
export const useApp = () => useContext(Context);
export const money = (x) =>
  "₹" + Number(x).toLocaleString("en-IN", { maximumFractionDigits: 2 });
export const title = (x) =>
  x.replaceAll("_", " ").replace(/^./, (x) => x.toUpperCase());
export const date = (t) =>
  new Date(t).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
export const photos = [
  "1513104890138-7c749659a591",
  "1568901346375-23c9450c58cd",
  "1603894584373-5ac82b2ae398",
  "1473093295043-cdd812d0e601",
  "1551024506-0bccd828d307",
];
export function photo(name) {
  const i = [
    /pizza|crust/i,
    /burger|bun/i,
    /curry|chicken|masala|paneer|indian/i,
    /pasta|penne/i,
    /sugar|doughnut|dessert/i,
  ].findIndex((r) => r.test(name));
  return i < 0 ? "/kitchen.svg" : "/" + photos[i] + ".jpg";
}
export function Empty({ children }) {
  return (
    <div className="panel text-center text-muted-foreground py-12">
      <Inbox className="mx-auto mb-3" />
      {children}
    </div>
  );
}
export function Back({ to = "/", children = "Explore restaurants" }) {
  return (
    <Link
      className="flex gap-2 items-center w-fit text-sm font-semibold mb-5 hover:text-primary"
      to={to}
    >
      <ArrowLeft size={16} />
      {children}
    </Link>
  );
}
export function SearchBox({ placeholder, value, onChange }) {
  return (
    <label className="relative block min-w-0">
      <Search
        size={18}
        className="absolute top-1/2 -translate-y-1/2 left-3 text-muted-foreground"
      />
      <Input
        className="pl-10 h-11 bg-white"
        aria-label={placeholder}
        type="search"
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </label>
  );
}
export function Modal({ trigger, name, description, children }) {
  const [open, set] = useState(false);
  return (
    <Dialog open={open} onOpenChange={set}>
      <DialogTrigger asChild>{trigger}</DialogTrigger>
      <DialogContent className="bg-white rounded-3xl max-h-[90dvh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{name}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        {children(() => set(false))}
      </DialogContent>
    </Dialog>
  );
}
export function Status({ value }) {
  let good = ["open", "active", "paid", "delivered", "available"].includes(
    value,
  );
  let bad = [
    "void",
    "cancelled",
    "rejected",
    "closed",
    "suspended",
    "refunded",
    "unavailable",
  ].includes(value);
  return (
    <Badge
      className={
        "capitalize px-2.5 py-1 rounded-full " +
        (good
          ? "bg-emerald-50 text-emerald-800"
          : bad
            ? "bg-red-50 text-red-800"
            : "bg-amber-50 text-amber-900")
      }
    >
      {value.replaceAll("_", " ")}
    </Badge>
  );
}
export function Form({
  fields = [],
  defaults = {},
  save,
  children,
  label,
  close,
}) {
  const { busy } = useApp();
  return (
    <form
      className="grid gap-4"
      onSubmit={async (e) => {
        e.preventDefault();
        const el = e.currentTarget;
        if (await save(Object.fromEntries(new FormData(el)))) {
          close?.();
          if (!defaults.id) el.reset();
        }
      }}
    >
      {fields.map((k) => (
        <label className="field" key={k}>
          {{
            tax_percent: "Tax (%)",
            delivery: "Delivery fee (₹)",
            price: "Price (₹)",
            address: "Delivery address",
          }[k] || title(k)}
          <Input
            required={k !== "description"}
            name={k}
            className="h-11"
            defaultValue={defaults[k] ?? ""}
            type={
              ["email", "password"].includes(k)
                ? k
                : ["price", "delivery", "tax_percent"].includes(k)
                  ? "number"
                  : k === "phone"
                    ? "tel"
                    : "text"
            }
            min={k === "price" ? 0.01 : 0}
            max={k === "tax_percent" ? 100 : undefined}
            step=".01"
            minLength={
              k === "password" && fields.includes("name") ? 15 : k === "address"
                ? 8
                : undefined
            }
            placeholder={
              k === "password" && fields.includes("name") ? "At least 15 characters" : k === "address" ? "House, street, area and PIN code" : undefined
            }
          />
        </label>
      ))}
      {children}
      <Button disabled={busy} size="lg">
        {label}
      </Button>
    </form>
  );
}
export function Confirm({ trigger, name, description, action }) {
  return (
    <Modal {...{ trigger, name, description }}>
      {(close) => (
        <div className="flex justify-end gap-3">
          <Button variant="outline" onClick={close}>
            Go back
          </Button>
          <Button
            variant="destructive"
            onClick={async () => {
              if (await action()) close();
            }}
          >
            Confirm
          </Button>
        </div>
      )}
    </Modal>
  );
}
