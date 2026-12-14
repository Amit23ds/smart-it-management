"use client";
import { useQuery } from "@tanstack/react-query";
import { get } from "@/lib/api";
import type { Expenses, Summary, Upcoming } from "@/lib/types";
import { count, date, money } from "@/lib/format";
import {
  Heading,
  Panel,
  Status,
  Loading,
  Failure,
  Empty,
  Utilization,
} from "./ui";
import {
  Laptop,
  Users,
  PackageCheck,
  Wrench,
  Wallet,
  Layers3,
  CreditCard,
  Calendar,
  CalendarClock,
  ShieldAlert,
  Ticket,
  TrendingDown,
  ArrowUpRight,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import Link from "next/link";
const colors = [
  "#177c72",
  "#4f86b7",
  "#d3a34d",
  "#a6b1c0",
  "#7968b0",
  "#78b7a5",
  "#d17e79",
  "#7894a9",
];
export function Dashboard() {
  const summary = useQuery({
    queryKey: ["dashboard", "summary"],
    queryFn: () => get<Summary>("/dashboard/summary"),
  });
  const expenses = useQuery({
    queryKey: ["dashboard", "expenses"],
    queryFn: () => get<Expenses>("/dashboard/expenses"),
  });
  const upcoming = useQuery({
    queryKey: ["dashboard", "upcoming"],
    queryFn: () => get<Upcoming>("/dashboard/upcoming-renewals"),
  });
  const s = summary.data;
  const e = expenses.data;
  const u = upcoming.data;
  const metrics = s
    ? [
        {
          label: "Total IT assets",
          value: count(s.total_it_assets),
          icon: Laptop,
        },
        {
          label: "Assigned assets",
          value: count(s.assigned_assets),
          icon: Users,
        },
        {
          label: "Available assets",
          value: count(s.available_assets),
          icon: PackageCheck,
        },
        {
          label: "Under maintenance",
          value: count(s.assets_under_maintenance),
          icon: Wrench,
        },
        {
          label: "Asset purchase value",
          value: money(s.total_asset_purchase_value),
          icon: Wallet,
        },
        {
          label: "Active subscriptions",
          value: count(s.active_subscriptions),
          icon: Layers3,
        },
        {
          label: "Monthly expenses",
          value: money(s.estimated_monthly_subscription_expenses),
          icon: CreditCard,
        },
        {
          label: "Annual expenses",
          value: money(s.estimated_annual_subscription_expenses),
          icon: Calendar,
        },
        {
          label: "Renewals in 30 days",
          value: count(s.subscriptions_renewing_within_30_days),
          icon: CalendarClock,
        },
        {
          label: "Warranties in 30 days",
          value: count(s.warranties_expiring_within_30_days),
          icon: ShieldAlert,
        },
        {
          label: "Unused licenses",
          value: count(s.total_unused_licenses),
          icon: Ticket,
        },
        {
          label: "Monthly unused cost",
          value: money(s.estimated_monthly_unused_license_cost),
          icon: TrendingDown,
        },
      ]
    : [];
  return (
    <>
      <Heading
        title="Technology overview"
        description="Monitor your inventory, subscriptions and recurring technology expenses."
        action={<span className="period">Live data · IST</span>}
      />
      {summary.isPending ? (
        <Loading />
      ) : summary.isError ? (
        <Failure error={summary.error} retry={() => void summary.refetch()} />
      ) : (
        <div className="metrics">
          {metrics.map(({ label, value, icon: Icon }) => (
            <div className="metric" key={label}>
              <div className="metric-top">
                <span>{label}</span>
                <span className="metric-icon">
                  <Icon size={18} />
                </span>
              </div>
              <strong>{value}</strong>
            </div>
          ))}
        </div>
      )}
      <div className="section-heading">
        <h2>Spend & inventory</h2>
        <p>Monthly recurring expenses include active subscriptions only.</p>
      </div>
      {expenses.isPending ? (
        <Loading />
      ) : expenses.isError ? (
        <Failure error={expenses.error} retry={() => void expenses.refetch()} />
      ) : (
        e && (
          <>
            <div className="chart-grid">
              <Panel
                title="Monthly spend by category"
                subtitle="Recurring subscription costs in INR"
              >
                {e.expenses_by_category.length ? (
                  <div className="chart chart-bar">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={e.expenses_by_category.map((x) => ({
                          ...x,
                          amount: Number(x.monthly_cost),
                        }))}
                        layout="vertical"
                        margin={{ left: 8, right: 20, top: 8, bottom: 8 }}
                      >
                        <CartesianGrid
                          strokeDasharray="3 3"
                          horizontal={false}
                        />
                        <XAxis
                          type="number"
                          tick={{ fontSize: 11 }}
                          tickFormatter={(v) =>
                            `₹${Number(v).toLocaleString("en-IN")}`
                          }
                        />
                        <YAxis
                          type="category"
                          dataKey="name"
                          width={125}
                          tick={{ fontSize: 10 }}
                        />
                        <Tooltip formatter={(v) => money(Number(v))} />
                        <Bar
                          dataKey="amount"
                          name="Monthly cost"
                          fill="#177c72"
                          radius={[0, 5, 5, 0]}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <Empty />
                )}
              </Panel>
              <Panel
                title="Asset status"
                subtitle="Distribution across lifecycle states"
              >
                {e.assets_by_status.length ? (
                  <>
                    <div className="chart donut">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={e.assets_by_status}
                            dataKey="count"
                            nameKey="name"
                            innerRadius="57%"
                            outerRadius="85%"
                            paddingAngle={2}
                          >
                            {e.assets_by_status.map((x, i) => (
                              <Cell
                                key={x.name}
                                fill={colors[i % colors.length]}
                              />
                            ))}
                          </Pie>
                          <Tooltip />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                    <div className="legend">
                      {e.assets_by_status.map((x, i) => (
                        <div key={x.name}>
                          <span
                            style={{ background: colors[i % colors.length] }}
                          />
                          {x.name}
                          <strong>{x.count}</strong>
                        </div>
                      ))}
                    </div>
                  </>
                ) : (
                  <Empty />
                )}
              </Panel>
            </div>
            <div className="chart-grid equal">
              <Panel
                title="Inventory by category"
                subtitle="Number of assets in each category"
              >
                {e.assets_by_category.length ? (
                  <div className="chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={e.assets_by_category}
                        margin={{ top: 10, right: 15, left: -15, bottom: 35 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis
                          dataKey="name"
                          interval={0}
                          angle={-25}
                          textAnchor="end"
                          height={65}
                          tick={{ fontSize: 10 }}
                        />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar
                          dataKey="count"
                          name="Assets"
                          fill="#4f86b7"
                          radius={[5, 5, 0, 0]}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <Empty />
                )}
              </Panel>
              <Panel
                title="License utilization"
                subtitle="Usage below 50% is highlighted"
              >
                {e.license_utilization.length ? (
                  <div className="license-list">
                    {e.license_utilization.map((x) => (
                      <div className="license-item" key={x.subscription_id}>
                        <div>
                          <Link href={`/subscriptions/${x.subscription_id}`}>
                            {x.subscription_name}
                          </Link>
                          <small>
                            {x.used_licenses} / {x.total_licenses} licenses
                          </small>
                        </div>
                        <Utilization
                          value={x.utilization_percentage}
                          low={x.low_utilization}
                        />
                      </div>
                    ))}
                  </div>
                ) : (
                  <Empty />
                )}
              </Panel>
            </div>
          </>
        )
      )}
      <div className="section-heading">
        <h2>Upcoming events</h2>
        <p>
          {u
            ? `${date(u.from_date)} – ${date(u.to_date)} · IST`
            : "Next 30 days"}
        </p>
      </div>
      {upcoming.isPending ? (
        <Loading />
      ) : upcoming.isError ? (
        <Failure error={upcoming.error} retry={() => void upcoming.refetch()} />
      ) : (
        u && (
          <div className="chart-grid equal">
            <Panel title="Subscription renewals">
              {u.upcoming_renewals.length ? (
                <div className="event-list">
                  {u.upcoming_renewals.map((x) => (
                    <Link
                      className="event"
                      key={x.id}
                      href={`/subscriptions/${x.id}`}
                    >
                      <span className="event-icon">
                        <CalendarClock size={19} />
                      </span>
                      <div>
                        <strong>{x.subscription_name}</strong>
                        <small>
                          {date(x.next_renewal_date)} · {x.billing_cycle}
                        </small>
                      </div>
                      <span className="event-value">
                        {money(x.subscription_cost)}
                      </span>
                      <ArrowUpRight size={15} />
                    </Link>
                  ))}
                </div>
              ) : (
                <Empty text="No renewals in this window." />
              )}
            </Panel>
            <Panel title="Warranty expirations">
              {u.upcoming_warranty_expirations.length ? (
                <div className="event-list">
                  {u.upcoming_warranty_expirations.map((x) => (
                    <Link className="event" key={x.id} href={`/assets/${x.id}`}>
                      <span className="event-icon">
                        <ShieldAlert size={19} />
                      </span>
                      <div>
                        <strong>{x.asset_name}</strong>
                        <small>
                          {x.asset_code} · {date(x.warranty_expiry_date)}
                        </small>
                      </div>
                      <Status value={x.asset_status} />
                      <ArrowUpRight size={15} />
                    </Link>
                  ))}
                </div>
              ) : (
                <Empty text="No warranties expiring in this window." />
              )}
            </Panel>
          </div>
        )
      )}
    </>
  );
}
