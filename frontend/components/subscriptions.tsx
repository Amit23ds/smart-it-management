"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Plus, ArrowUpRight, RefreshCw } from "lucide-react";
import { all, get, save } from "@/lib/api";
import {
  BILLING,
  SUB_CATEGORIES,
  SUB_STATUSES,
  type Subscription,
} from "@/lib/types";
import { date, money } from "@/lib/format";
import {
  Heading,
  Panel,
  Status,
  Loading,
  Failure,
  Empty,
  Notice,
  SelectFilter,
  Utilization,
} from "./ui";
import { SubscriptionForm } from "./forms";
export function Subscriptions() {
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [cycle, setCycle] = useState("");
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("created_at:desc");
  const [sortBy, sortOrder] = sort.split(":");
  const rows = useQuery({
    queryKey: ["subscriptions", category, status, cycle, search, sort],
    queryFn: () =>
      all<Subscription>("/subscriptions", {
        category,
        status,
        billing_cycle: cycle,
        search: search.trim(),
        sort_by: sortBy,
        sort_order: sortOrder,
      }),
  });
  return (
    <>
      <Heading
        title="Subscriptions"
        description="Manage software, cloud services, license usage and renewal dates."
        action={
          <Link href="/subscriptions/new" className="button primary">
            <Plus size={18} /> New subscription
          </Link>
        }
      />
      <Panel
        title="Subscription directory"
        subtitle={
          rows.data
            ? `${rows.data.length} matching subscriptions`
            : "Recurring technology services"
        }
      >
        <div className="filters">
          <label className="filter grow">
            <span>Search</span>
            <input
              placeholder="Name or service provider"
              maxLength={150}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          <SelectFilter
            label="Category"
            value={category}
            options={SUB_CATEGORIES}
            onChange={setCategory}
          />
          <SelectFilter
            label="Status"
            value={status}
            options={SUB_STATUSES}
            onChange={setStatus}
          />
          <SelectFilter
            label="Billing cycle"
            value={cycle}
            options={BILLING}
            onChange={setCycle}
          />
          <label className="filter">
            <span>Sort by</span>
            <select value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="created_at:desc">Recently added</option>
              <option value="next_renewal_date:asc">Renewal date</option>
              <option value="subscription_cost:asc">Cost: low to high</option>
              <option value="subscription_cost:desc">Cost: high to low</option>
            </select>
          </label>
        </div>
        {rows.isPending ? (
          <Loading />
        ) : rows.isError ? (
          <Failure error={rows.error} retry={() => void rows.refetch()} />
        ) : !rows.data.length ? (
          <Empty />
        ) : (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Subscription</th>
                  <th>Provider</th>
                  <th>Category</th>
                  <th>Cost / cycle</th>
                  <th>Next renewal</th>
                  <th>License utilization</th>
                  <th>Status</th>
                  <th>Details</th>
                </tr>
              </thead>
              <tbody>
                {rows.data.map((s) => (
                  <tr key={s.id}>
                    <td>
                      <Link
                        className="table-name"
                        href={`/subscriptions/${s.id}`}
                      >
                        {s.subscription_name}
                      </Link>
                    </td>
                    <td>{s.service_provider}</td>
                    <td>{s.subscription_category}</td>
                    <td className="numeric">
                      {money(s.subscription_cost)}
                      <small className="subtext">{s.billing_cycle}</small>
                    </td>
                    <td>{date(s.next_renewal_date)}</td>
                    <td>
                      <Utilization
                        value={s.license_utilization}
                        low={s.low_utilization}
                      />
                      <small className="subtext">
                        {s.used_licenses}/{s.total_licenses} used
                      </small>
                    </td>
                    <td>
                      <Status value={s.subscription_status} />
                    </td>
                    <td>
                      <Link
                        href={`/subscriptions/${s.id}`}
                        className="icon-button"
                        aria-label={`View ${s.subscription_name}`}
                      >
                        <ArrowUpRight size={18} />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </>
  );
}
export function NewSubscription() {
  const qc = useQueryClient();
  const router = useRouter();
  const mutation = useMutation({
    mutationFn: (body: Record<string, unknown>) =>
      save<Subscription>("/subscriptions", "POST", body),
    onSuccess: async (s) => {
      await Promise.all([
        qc.invalidateQueries({ queryKey: ["subscriptions"] }),
        qc.invalidateQueries({ queryKey: ["dashboard"] }),
      ]);
      router.push(`/subscriptions/${s.id}?created=1`);
    },
  });
  return (
    <>
      <Heading
        title="New subscription"
        description="Register a recurring service, its costs and purchased licenses."
        back="/subscriptions"
      />
      <Panel title="Subscription information">
        <SubscriptionForm
          onSave={(body) => mutation.mutate(body)}
          busy={mutation.isPending}
          error={mutation.error}
        />
      </Panel>
    </>
  );
}
export function SubscriptionDetail({ id }: { id: string }) {
  const qc = useQueryClient();
  const [message, setMessage] = useState(() =>
    typeof window !== "undefined" &&
    new URLSearchParams(window.location.search).has("created")
      ? "Subscription created successfully."
      : "",
  );
  const sub = useQuery({
    queryKey: ["subscription", id],
    queryFn: () => get<Subscription>(`/subscriptions/${id}`),
  });
  const refresh = async (s: Subscription, message: string) => {
    qc.setQueryData(["subscription", id], s);
    setMessage(message);
    await Promise.all([
      qc.invalidateQueries({ queryKey: ["subscriptions"] }),
      qc.invalidateQueries({ queryKey: ["dashboard"] }),
    ]);
  };
  const edit = useMutation({
    mutationFn: (body: Record<string, unknown>) =>
      save<Subscription>(`/subscriptions/${id}`, "PATCH", body),
    onSuccess: (s) => refresh(s, "Subscription updated successfully."),
  });
  const renew = useMutation({
    mutationFn: () => save<Subscription>(`/subscriptions/${id}/renew`, "POST"),
    onSuccess: (s) => refresh(s, "Subscription renewed successfully."),
  });
  if (sub.isPending)
    return (
      <>
        <Heading
          title="Subscription details"
          description="Loading service information"
          back="/subscriptions"
        />
        <Loading />
      </>
    );
  if (sub.isError)
    return (
      <>
        <Heading
          title="Subscription details"
          description="Service information"
          back="/subscriptions"
        />
        <Failure error={sub.error} retry={() => void sub.refetch()} />
      </>
    );
  const s = sub.data;
  const busy = edit.isPending || renew.isPending;
  return (
    <>
      <Heading
        title={s.subscription_name}
        description={`${s.service_provider} · ${s.subscription_category}`}
        back="/subscriptions"
        action={<Status value={s.subscription_status} />}
      />
      <Notice message={message} />
      <div className="detail-grid">
        <div>
          <Panel
            title="Subscription details"
            subtitle="Manage billing, licenses, renewal dates and notes"
          >
            <SubscriptionForm
              key={`${s.id}:${s.updated_at}:${s.next_renewal_date}`}
              subscription={s}
              onSave={(body) => {
                setMessage("");
                edit.mutate(body);
              }}
              busy={busy}
              error={edit.error}
            />
          </Panel>
        </div>
        <div className="stack">
          <Panel
            title="Renewal"
            subtitle="Advance the renewal date by one billing cycle"
          >
            <div className="renew-date">{date(s.next_renewal_date)}</div>
            <p className="muted">
              {s.billing_cycle} · Auto-renewal{" "}
              {s.auto_renewal ? "enabled" : "disabled"}
            </p>
            <button
              className="button primary full"
              disabled={busy || s.subscription_status !== "Active"}
              onClick={() => {
                if (
                  window.confirm(
                    `Renew ${s.subscription_name} for one billing cycle?`,
                  )
                ) {
                  setMessage("");
                  renew.mutate();
                }
              }}
            >
              <RefreshCw size={17} /> Renew subscription
            </button>
            {s.subscription_status !== "Active" && (
              <p className="muted">Only active subscriptions can be renewed.</p>
            )}
            {renew.isError && <Failure error={renew.error} />}
            <p className="muted">No payment is processed.</p>
          </Panel>
          <Panel title="Cost & utilization">
            <dl className="facts">
              <dt>Monthly equivalent</dt>
              <dd>{money(s.monthly_equivalent_cost)}</dd>
              <dt>Annual equivalent</dt>
              <dd>{money(s.annual_equivalent_cost)}</dd>
              <dt>Unused licenses</dt>
              <dd>{s.unused_licenses}</dd>
              <dt>Estimated unused cost / month</dt>
              <dd>{money(s.estimated_monthly_unused_license_cost)}</dd>
            </dl>
            <Utilization
              value={s.license_utilization}
              low={s.low_utilization}
            />
            <p className="muted">
              {s.used_licenses} of {s.total_licenses} licenses used. Unused cost
              is an allocation estimate, not guaranteed savings.
            </p>
            {s.subscription_status !== "Active" && (
              <p className="muted">
                Inactive subscription costs are excluded from dashboard totals.
              </p>
            )}
          </Panel>
        </div>
      </div>
    </>
  );
}
