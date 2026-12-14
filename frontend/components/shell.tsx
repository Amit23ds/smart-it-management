"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Users,
  Laptop,
  Layers3,
  Box,
  Menu,
  X,
} from "lucide-react";
import { useState, type ReactNode } from "react";
const nav = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/employees", label: "Employees", icon: Users },
  { href: "/assets", label: "IT assets", icon: Laptop },
  { href: "/subscriptions", label: "Subscriptions", icon: Layers3 },
];
export function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const current =
    nav.find((n) =>
      n.href === "/" ? pathname === "/" : pathname.startsWith(n.href),
    )?.label || "Workspace";
  return (
    <div className="shell">
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <Link href="/" className="brand" onClick={() => setOpen(false)}>
          <span className="brand-mark">
            <Box size={23} />
          </span>
          <span>
            AssetFlow<small>IT MANAGEMENT</small>
          </span>
        </Link>
        <div className="nav-label">WORKSPACE</div>
        <nav>
          {nav.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              onClick={() => setOpen(false)}
              className={
                (href === "/" ? pathname === "/" : pathname.startsWith(href))
                  ? "nav-link active"
                  : "nav-link"
              }
            >
              <Icon size={19} />
              {label}
            </Link>
          ))}
        </nav>
        <div className="sidebar-foot">
          <span className="avatar">IT</span>
          <div>
            Internal workspace<small>Technology operations</small>
          </div>
        </div>
      </aside>
      {open && (
        <button
          aria-label="Close navigation"
          className="overlay"
          onClick={() => setOpen(false)}
        />
      )}
      <div className="workspace">
        <header className="topbar">
          <button
            className="mobile-menu icon-button"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
          <span className="breadcrumb">
            Workspace <span>/</span> <strong>{current}</strong>
          </span>
          <span className="top-tag">INR · IST</span>
        </header>
        <main className="main">{children}</main>
      </div>
    </div>
  );
}
