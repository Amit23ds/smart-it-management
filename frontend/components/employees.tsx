"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { Plus, Pencil, Laptop, X } from "lucide-react";
import { all, get, save } from "@/lib/api";
import { EMPLOYMENT, type Employee, type Asset } from "@/lib/types";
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
import { EmployeeForm } from "./forms";
export function Employees() {
  const qc = useQueryClient();
  const [department, setDepartment] = useState("");
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const [editor, setEditor] = useState<number | "new" | null>(null);
  const [message, setMessage] = useState("");
  const employees = useQuery({
    queryKey: ["employees"],
    queryFn: () => all<Employee>("/employees"),
  });
  const detail = useQuery({
    queryKey: ["employee", editor],
    queryFn: () => get<Employee>(`/employees/${editor}`),
    enabled: typeof editor === "number",
  });
  const assets = useQuery({
    queryKey: ["assets", "employee", editor],
    queryFn: () =>
      all<Asset>("/assets", { assigned_employee_id: editor as number }),
    enabled: typeof editor === "number",
  });
  const mutation = useMutation({
    mutationFn: (body: Record<string, unknown>) =>
      save<Employee>(
        editor === "new" ? "/employees" : `/employees/${editor}`,
        editor === "new" ? "POST" : "PATCH",
        body,
      ),
    onSuccess: async () => {
      setMessage(
        editor === "new"
          ? "Employee created successfully."
          : "Employee updated successfully.",
      );
      setEditor(null);
      await Promise.all([
        qc.invalidateQueries({ queryKey: ["employees"] }),
        qc.invalidateQueries({ queryKey: ["employee"] }),
        qc.invalidateQueries({ queryKey: ["assets"] }),
        qc.invalidateQueries({ queryKey: ["dashboard"] }),
      ]);
    },
  });
  const rows = employees.data ?? [];
  const departments = [...new Set(rows.map((e) => e.department))].sort();
  const filtered = rows.filter(
    (e) =>
      (!department || e.department === department) &&
      (!status || e.employment_status === status) &&
      [e.employee_name, e.employee_id, e.email].some((v) =>
        v.toLowerCase().includes(search.trim().toLowerCase()),
      ),
  );
  function open(id: number | "new") {
    mutation.reset();
    setMessage("");
    setEditor(id);
  }
  return (
    <>
      <Heading
        title="Employees"
        description="Manage your people, departments and equipment allocations."
        action={
          <button className="button primary" onClick={() => open("new")}>
            <Plus size={18} /> Add employee
          </button>
        }
      />
      <Notice message={message} />
      {editor !== null && (
        <Panel title={editor === "new" ? "New employee" : "Employee details"}>
          <div className="editor-close">
            <button
              className="button secondary small"
              onClick={() => setEditor(null)}
              disabled={mutation.isPending}
            >
              <X size={15} /> Close
            </button>
          </div>
          {editor !== "new" && detail.isPending ? (
            <Loading />
          ) : editor !== "new" && detail.isError ? (
            <Failure error={detail.error} retry={() => void detail.refetch()} />
          ) : (
            <EmployeeForm
              key={editor}
              employee={editor === "new" ? undefined : detail.data}
              onSave={(body) => mutation.mutate(body)}
              busy={mutation.isPending}
              error={mutation.error}
            />
          )}{" "}
          {typeof editor === "number" && (
            <div className="assigned-list">
              <h3>
                <Laptop size={18} /> Assigned equipment
              </h3>
              {assets.isPending ? (
                <Loading />
              ) : assets.isError ? (
                <Failure
                  error={assets.error}
                  retry={() => void assets.refetch()}
                />
              ) : !assets.data?.length ? (
                <Empty text="No assets assigned." />
              ) : (
                assets.data.map((a) => (
                  <Link
                    key={a.id}
                    href={`/assets/${a.id}`}
                    className="assigned-item"
                  >
                    {a.asset_name} <span>{a.asset_code}</span>
                  </Link>
                ))
              )}
            </div>
          )}
        </Panel>
      )}
      <Panel
        title="Employee directory"
        subtitle={`${filtered.length} matching records`}
      >
        <div className="filters">
          <label className="filter grow">
            <span>Search</span>
            <input
              placeholder="Name, ID or email"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          <SelectFilter
            label="Department"
            value={department}
            options={departments}
            onChange={setDepartment}
          />
          <SelectFilter
            label="Status"
            value={status}
            options={EMPLOYMENT}
            onChange={setStatus}
          />
        </div>
        {employees.isPending ? (
          <Loading />
        ) : employees.isError ? (
          <Failure
            error={employees.error}
            retry={() => void employees.refetch()}
          />
        ) : !filtered.length ? (
          <Empty />
        ) : (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Employee</th>
                  <th>Employee ID</th>
                  <th>Email</th>
                  <th>Department</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((e) => (
                  <tr key={e.id}>
                    <td>
                      <div className="person">
                        <span className="person-avatar">
                          {e.employee_name
                            .split(/\s+/)
                            .slice(0, 2)
                            .map((x) => x[0])
                            .join("")}
                        </span>
                        <strong>{e.employee_name}</strong>
                      </div>
                    </td>
                    <td className="mono">{e.employee_id}</td>
                    <td>{e.email}</td>
                    <td>{e.department}</td>
                    <td>
                      <Status value={e.employment_status} />
                    </td>
                    <td>
                      <button
                        className="button secondary small"
                        onClick={() => open(e.id)}
                      >
                        <Pencil size={14} /> Edit
                      </button>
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
