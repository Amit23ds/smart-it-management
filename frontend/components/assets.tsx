"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Plus, ArrowUpRight, Laptop, UserRound, Undo2 } from "lucide-react";
import { all, get, save } from "@/lib/api";
import {
  ASSET_CATEGORIES,
  ASSET_STATUSES,
  type Asset,
  type Employee,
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
} from "./ui";
import { AssetForm } from "./forms";
export function Assets() {
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [employee, setEmployee] = useState("");
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("created_at:desc");
  const [sortBy, sortOrder] = sort.split(":");
  const employees = useQuery({
    queryKey: ["employees"],
    queryFn: () => all<Employee>("/employees"),
  });
  const rows = useQuery({
    queryKey: ["assets", category, status, employee, search, sort],
    queryFn: () =>
      all<Asset>("/assets", {
        category,
        status,
        assigned_employee_id: employee,
        search: search.trim(),
        sort_by: sortBy,
        sort_order: sortOrder,
      }),
  });
  return (
    <>
      <Heading
        title="IT assets"
        description="Track company equipment, warranties and employee assignments."
        action={
          <Link className="button primary" href="/assets/new">
            <Plus size={18} /> Register asset
          </Link>
        }
      />
      <Panel
        title="Asset inventory"
        subtitle={
          rows.data
            ? `${rows.data.length} matching assets`
            : "Equipment directory"
        }
      >
        <div className="filters">
          <label className="filter grow">
            <span>Search</span>
            <input
              placeholder="Name, ID or serial number"
              maxLength={150}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          <SelectFilter
            label="Category"
            value={category}
            options={ASSET_CATEGORIES}
            onChange={setCategory}
          />
          <SelectFilter
            label="Status"
            value={status}
            options={ASSET_STATUSES}
            onChange={setStatus}
          />
          <label className="filter">
            <span>Assigned employee</span>
            <select
              value={employee}
              onChange={(e) => setEmployee(e.target.value)}
            >
              <option value="">All</option>
              {employees.data?.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.employee_name}
                </option>
              ))}
            </select>
          </label>
          <label className="filter">
            <span>Sort by</span>
            <select value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="created_at:desc">Recently added</option>
              <option value="purchase_price:asc">Price: low to high</option>
              <option value="purchase_price:desc">Price: high to low</option>
              <option value="purchase_date:desc">Purchase: newest</option>
              <option value="purchase_date:asc">Purchase: oldest</option>
            </select>
          </label>
        </div>
        {employees.isError && (
          <Failure
            error={employees.error}
            retry={() => void employees.refetch()}
          />
        )}{" "}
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
                  <th>Asset / ID</th>
                  <th>Category</th>
                  <th>Brand</th>
                  <th>Purchase price</th>
                  <th>Assigned to</th>
                  <th>Warranty expiry</th>
                  <th>Status</th>
                  <th>Details</th>
                </tr>
              </thead>
              <tbody>
                {rows.data.map((a) => (
                  <tr key={a.id}>
                    <td>
                      <Link className="table-name" href={`/assets/${a.id}`}>
                        {a.asset_name}
                      </Link>
                      <small className="subtext mono">{a.asset_code}</small>
                    </td>
                    <td>{a.asset_category}</td>
                    <td>{a.brand}</td>
                    <td className="numeric">{money(a.purchase_price)}</td>
                    <td>{a.assigned_employee?.employee_name ?? "—"}</td>
                    <td>{date(a.warranty_expiry_date)}</td>
                    <td>
                      <Status value={a.asset_status} />
                    </td>
                    <td>
                      <Link
                        className="icon-button"
                        aria-label={`View ${a.asset_name}`}
                        href={`/assets/${a.id}`}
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
export function NewAsset() {
  const qc = useQueryClient();
  const router = useRouter();
  const mutation = useMutation({
    mutationFn: (body: Record<string, unknown>) =>
      save<Asset>("/assets", "POST", body),
    onSuccess: async (a) => {
      await Promise.all([
        qc.invalidateQueries({ queryKey: ["assets"] }),
        qc.invalidateQueries({ queryKey: ["dashboard"] }),
      ]);
      router.push(`/assets/${a.id}?created=1`);
    },
  });
  return (
    <>
      <Heading
        title="Register IT asset"
        description="Add equipment to the inventory. New assets start as Available."
        back="/assets"
      />
      <Panel title="Equipment information">
        <AssetForm
          onSave={(body) => mutation.mutate(body)}
          busy={mutation.isPending}
          error={mutation.error}
        />
      </Panel>
    </>
  );
}
export function AssetDetail({ id }: { id: string }) {
  const qc = useQueryClient();
  const [selected, setSelected] = useState("");
  const [message, setMessage] = useState(() =>
    typeof window !== "undefined" &&
    new URLSearchParams(window.location.search).has("created")
      ? "Asset registered successfully."
      : "",
  );
  const asset = useQuery({
    queryKey: ["asset", id],
    queryFn: () => get<Asset>(`/assets/${id}`),
  });
  const employees = useQuery({
    queryKey: ["employees", "active"],
    queryFn: () => all<Employee>("/employees", { employment_status: "Active" }),
  });
  const refresh = async (a: Asset, message: string) => {
    qc.setQueryData(["asset", id], a);
    setMessage(message);
    setSelected("");
    await Promise.all([
      qc.invalidateQueries({ queryKey: ["assets"] }),
      qc.invalidateQueries({ queryKey: ["dashboard"] }),
    ]);
  };
  const edit = useMutation({
    mutationFn: (body: Record<string, unknown>) =>
      save<Asset>(`/assets/${id}`, "PATCH", body),
    onSuccess: (a) => refresh(a, "Asset details updated successfully."),
  });
  const allocation = useMutation({
    mutationFn: (action: "assign" | "unassign") =>
      save<Asset>(
        `/assets/${id}/${action}`,
        "POST",
        action === "assign" ? { employee_id: Number(selected) } : undefined,
      ),
    onSuccess: (a, action) =>
      refresh(
        a,
        action === "assign"
          ? "Asset assigned successfully."
          : "Asset returned successfully.",
      ),
  });
  if (asset.isPending)
    return (
      <>
        <Heading
          title="Asset details"
          description="Loading equipment information"
          back="/assets"
        />
        <Loading />
      </>
    );
  if (asset.isError)
    return (
      <>
        <Heading
          title="Asset details"
          description="Equipment information"
          back="/assets"
        />
        <Failure error={asset.error} retry={() => void asset.refetch()} />
      </>
    );
  const a = asset.data;
  const busy = edit.isPending || allocation.isPending;
  return (
    <>
      <Heading
        title={a.asset_name}
        description={`${a.asset_code} · ${a.asset_category} · ${a.brand}`}
        back="/assets"
        action={<Status value={a.asset_status} />}
      />
      <Notice message={message} />
      <div className="detail-grid">
        <div>
          <Panel
            title="Asset details"
            subtitle="Update equipment information and notes"
          >
            <AssetForm
              key={`${a.id}:${a.updated_at}:${a.asset_status}`}
              asset={a}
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
            title="Assignment"
            subtitle="Manage the current equipment holder"
          >
            {a.assigned_employee ? (
              <>
                <div className="assignment">
                  <span className="event-icon">
                    <UserRound size={22} />
                  </span>
                  <div>
                    <strong>{a.assigned_employee.employee_name}</strong>
                    <small>
                      {a.assigned_employee.employee_id} ·{" "}
                      {a.assigned_employee.department}
                    </small>
                  </div>
                </div>
                <button
                  className="button secondary full"
                  disabled={busy}
                  onClick={() => {
                    if (
                      window.confirm(
                        `Return ${a.asset_name} to available inventory?`,
                      )
                    ) {
                      setMessage("");
                      allocation.mutate("unassign");
                    }
                  }}
                >
                  <Undo2 size={16} /> Unassign asset
                </button>
              </>
            ) : a.asset_status === "Available" ? (
              <>
                <label className="filter">
                  <span>Choose an active employee</span>
                  <select
                    value={selected}
                    onChange={(e) => setSelected(e.target.value)}
                    disabled={busy || employees.isPending || employees.isError}
                  >
                    <option value="">Select employee</option>
                    {employees.data?.map((e) => (
                      <option key={e.id} value={e.id}>
                        {e.employee_name} ({e.employee_id})
                      </option>
                    ))}
                  </select>
                </label>
                {employees.isError && (
                  <Failure
                    error={employees.error}
                    retry={() => void employees.refetch()}
                  />
                )}
                <button
                  className="button primary full"
                  disabled={!selected || busy}
                  onClick={() => {
                    setMessage("");
                    allocation.mutate("assign");
                  }}
                >
                  Assign asset
                </button>
              </>
            ) : (
              <p className="muted">
                Set the asset to Available before assigning it.
              </p>
            )}
            {allocation.isError && <Failure error={allocation.error} />}
          </Panel>
          <Panel title="Asset summary">
            <div className="summary-icon">
              <Laptop size={26} />
            </div>
            <dl className="facts">
              <dt>Purchase price</dt>
              <dd>{money(a.purchase_price)}</dd>
              <dt>Purchase date</dt>
              <dd>{date(a.purchase_date)}</dd>
              <dt>Warranty expiry</dt>
              <dd>{date(a.warranty_expiry_date)}</dd>
              <dt>Serial number</dt>
              <dd>{a.serial_number}</dd>
            </dl>
            <p className="muted">
              Unassign equipment before changing an Assigned status.
            </p>
          </Panel>
        </div>
      </div>
    </>
  );
}
