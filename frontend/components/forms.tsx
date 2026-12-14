"use client";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Failure } from "./ui";
import {
  ASSET_CATEGORIES,
  ASSET_STATUSES,
  BILLING,
  EMPLOYMENT,
  SUB_CATEGORIES,
  SUB_STATUSES,
  type Asset,
  type Employee,
  type Subscription,
} from "@/lib/types";
import { istToday } from "@/lib/format";
type Values = Record<string, string>;
type Field = {
  key: string;
  label: string;
  type?: "text" | "email" | "date" | "money" | "integer" | "textarea";
  options?: readonly string[];
  max?: number;
  min?: number;
  optional?: boolean;
  wide?: boolean;
};
const employeeFields: Field[] = [
  { key: "employee_id", label: "Employee ID", max: 50 },
  { key: "employee_name", label: "Full name", max: 150 },
  { key: "email", label: "Email address", type: "email", max: 255 },
  { key: "department", label: "Department", max: 100 },
  { key: "employment_status", label: "Employment status", options: EMPLOYMENT },
];
const assetFields: Field[] = [
  { key: "asset_code", label: "Asset ID", max: 50 },
  { key: "asset_name", label: "Asset name", max: 150 },
  { key: "asset_category", label: "Category", options: ASSET_CATEGORIES },
  { key: "brand", label: "Brand", max: 100 },
  { key: "model", label: "Model", max: 100 },
  { key: "serial_number", label: "Serial number", max: 100 },
  { key: "purchase_date", label: "Purchase date", type: "date" },
  { key: "purchase_price", label: "Purchase price (₹)", type: "money" },
  { key: "warranty_expiry_date", label: "Warranty expiry", type: "date" },
  {
    key: "notes",
    label: "Additional notes",
    type: "textarea",
    optional: true,
    wide: true,
  },
];
const subFields: Field[] = [
  { key: "subscription_name", label: "Subscription name", max: 150 },
  { key: "service_provider", label: "Service provider", max: 150 },
  { key: "subscription_category", label: "Category", options: SUB_CATEGORIES },
  { key: "subscription_cost", label: "Billing cost (₹)", type: "money" },
  { key: "billing_cycle", label: "Billing cycle", options: BILLING },
  { key: "subscription_start_date", label: "Start date", type: "date" },
  { key: "next_renewal_date", label: "Next renewal date", type: "date" },
  {
    key: "total_licenses",
    label: "Purchased licenses",
    type: "integer",
    min: 1,
  },
  { key: "used_licenses", label: "Used licenses", type: "integer", min: 0 },
  {
    key: "subscription_status",
    label: "Subscription status",
    options: SUB_STATUSES,
  },
  {
    key: "auto_renewal",
    label: "Auto-renewal (informational)",
    options: ["Yes", "No"],
  },
  {
    key: "notes",
    label: "Additional notes",
    type: "textarea",
    optional: true,
    wide: true,
  },
];
function defaults(fields: Field[], initial: object) {
  const obj = initial as Record<string, unknown>;
  return Object.fromEntries(
    fields.map((f) => [
      f.key,
      f.key === "auto_renewal"
        ? obj[f.key]
          ? "Yes"
          : "No"
        : String(obj[f.key] ?? f.options?.[0] ?? ""),
    ]),
  );
}
function validation(fields: Field[], kind: string) {
  return z.record(z.string(), z.string()).superRefine((v, ctx) => {
    const err = (key: string, message: string) =>
      ctx.addIssue({ code: "custom", path: [key], message });
    for (const f of fields) {
      const value = (v[f.key] ?? "").trim();
      if (!value) {
        if (!f.optional) err(f.key, "Required");
        continue;
      }
      if (f.max && value.length > f.max)
        err(f.key, `Maximum ${f.max} characters`);
      if (f.options && !f.options.includes(value))
        err(f.key, "Select a valid option");
      if (f.type === "email" && !z.email().safeParse(value).success)
        err(f.key, "Enter a valid email address");
      if (
        f.type === "money" &&
        (!/^\d{1,12}(\.\d{1,2})?$/.test(value) || Number(value) <= 0)
      )
        err(
          f.key,
          "Enter a positive amount with up to 12 whole digits and 2 decimal places",
        );
      if (
        f.type === "integer" &&
        (!/^\d+$/.test(value) ||
          Number(value) < (f.min ?? 0) ||
          Number(value) > 2147483647)
      )
        err(f.key, `Enter a whole number from ${f.min ?? 0} to 2147483647`);
      if (
        f.type === "date" &&
        (!/^\d{4}-\d{2}-\d{2}$/.test(value) || value.startsWith("0000"))
      )
        err(f.key, "Enter a valid date");
    }
    if (
      kind === "asset" &&
      v.purchase_date &&
      v.warranty_expiry_date &&
      v.warranty_expiry_date < v.purchase_date
    )
      err("warranty_expiry_date", "Warranty cannot expire before purchase");
    if (kind === "subscription") {
      if (
        v.next_renewal_date &&
        v.subscription_start_date &&
        v.next_renewal_date < v.subscription_start_date
      )
        err("next_renewal_date", "Renewal cannot precede start date");
      if (Number(v.used_licenses) > Number(v.total_licenses))
        err("used_licenses", "Used licenses cannot exceed purchased licenses");
    }
  });
}
function EntityForm({
  fields,
  initial,
  kind,
  onSave,
  busy,
  error,
  label,
}: {
  fields: Field[];
  initial: object;
  kind: string;
  onSave: (body: Record<string, unknown>) => void;
  busy: boolean;
  error: unknown;
  label: string;
}) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<Values>({
    defaultValues: defaults(fields, initial),
    resolver: zodResolver(validation(fields, kind)),
  });
  function submit(values: Values) {
    const payload: Record<string, unknown> = {};
    for (const f of fields) {
      const value = values[f.key].trim();
      payload[f.key] =
        f.key === "auto_renewal"
          ? value === "Yes"
          : f.type === "integer"
            ? Number(value)
            : f.optional && !value
              ? null
              : value;
    }
    onSave(payload);
  }
  return (
    <form noValidate onSubmit={handleSubmit(submit)}>
      <fieldset disabled={busy} className="form-grid">
        {fields.map((f) => (
          <div className={`field ${f.wide ? "wide" : ""}`} key={f.key}>
            <label htmlFor={f.key}>
              {f.label}
              {!f.optional && <span className="required"> *</span>}
            </label>
            {f.options ? (
              <select id={f.key} {...register(f.key)}>
                {f.options.map((o) => (
                  <option key={o}>{o}</option>
                ))}
              </select>
            ) : f.type === "textarea" ? (
              <textarea id={f.key} rows={4} {...register(f.key)} />
            ) : (
              <input
                id={f.key}
                type={
                  f.type === "email"
                    ? "email"
                    : f.type === "date"
                      ? "date"
                      : "text"
                }
                inputMode={
                  f.type === "money"
                    ? "decimal"
                    : f.type === "integer"
                      ? "numeric"
                      : undefined
                }
                {...register(f.key)}
                aria-invalid={!!errors[f.key]}
              />
            )}{" "}
            {errors[f.key]?.message && (
              <span className="field-error">
                {String(errors[f.key]?.message)}
              </span>
            )}
          </div>
        ))}
      </fieldset>
      {error != null && <Failure error={error} />}
      <div className="form-actions">
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : label}
        </button>
      </div>
    </form>
  );
}
type Props = {
  onSave: (body: Record<string, unknown>) => void;
  busy: boolean;
  error: unknown;
};
export function EmployeeForm({
  employee,
  ...props
}: Props & {
  employee?: Employee;
}) {
  return (
    <EntityForm
      {...props}
      fields={employeeFields}
      initial={employee ?? { employment_status: "Active" }}
      kind="employee"
      label={employee ? "Save changes" : "Create employee"}
    />
  );
}
export function AssetForm({
  asset,
  ...props
}: Props & {
  asset?: Asset;
}) {
  const fields = asset
    ? [
        ...assetFields.slice(0, -1),
        {
          key: "asset_status",
          label: "Asset status",
          options:
            asset.asset_status === "Assigned"
              ? ["Assigned"]
              : ASSET_STATUSES.filter((s) => s !== "Assigned"),
        },
        assetFields[assetFields.length - 1],
      ]
    : assetFields;
  return (
    <EntityForm
      {...props}
      fields={fields}
      initial={asset ?? { purchase_date: istToday() }}
      kind="asset"
      label={asset ? "Save changes" : "Register asset"}
    />
  );
}
export function SubscriptionForm({
  subscription,
  ...props
}: Props & {
  subscription?: Subscription;
}) {
  return (
    <EntityForm
      {...props}
      fields={subFields}
      initial={
        subscription ?? {
          subscription_start_date: istToday(),
          total_licenses: 1,
          used_licenses: 0,
          subscription_status: "Active",
          auto_renewal: false,
        }
      }
      kind="subscription"
      label={subscription ? "Save changes" : "Create subscription"}
    />
  );
}
