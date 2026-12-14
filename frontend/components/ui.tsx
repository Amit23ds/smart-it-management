"use client";
import Link from "next/link";
import { AlertCircle, ArrowLeft, Inbox, LoaderCircle } from "lucide-react";
import type { ReactNode } from "react";
export function Heading({
  title,
  description,
  action,
  back,
}: {
  title: string;
  description: string;
  action?: ReactNode;
  back?: string;
}) {
  return (
    <>
      <div>
        {back && (
          <Link className="back" href={back}>
            <ArrowLeft size={16} /> Back to list
          </Link>
        )}
      </div>
      <div className="heading">
        <div>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>
        {action}
      </div>
    </>
  );
}
export function Panel({
  title,
  subtitle,
  children,
}: {
  title?: string;
  subtitle?: string;
  children: ReactNode;
}) {
  return (
    <section className="panel">
      {title && (
        <div className="panel-title">
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
      )}
      {children}
    </section>
  );
}
export function Status({ value }: { value: string }) {
  const tone = ["Active", "Available"].includes(value)
    ? "good"
    : value === "Assigned"
      ? "blue"
      : value === "Under Maintenance"
        ? "warn"
        : ["Expired", "Cancelled", "Retired", "Inactive"].includes(value)
          ? "muted"
          : "blue";
  return (
    <span className={`status ${tone}`}>
      <span />
      {value}
    </span>
  );
}
export function Loading() {
  return (
    <div className="loading" role="status">
      <LoaderCircle className="spin" size={22} /> Loading records…
    </div>
  );
}
export function Failure({
  error,
  retry,
}: {
  error: unknown;
  retry?: () => void;
}) {
  return (
    <div className="error" role="alert">
      <AlertCircle size={19} />
      <div>
        {error instanceof Error ? error.message : "Something went wrong."}
        {retry && (
          <div>
            <button className="button secondary small" onClick={retry}>
              Try again
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
export function Empty({
  text = "No records match your filters.",
}: {
  text?: string;
}) {
  return (
    <div className="empty">
      <Inbox size={29} />
      <p>{text}</p>
    </div>
  );
}
export function Notice({ message }: { message: string }) {
  return message ? (
    <div className="notice" role="status">
      {message}
    </div>
  ) : null;
}
export function SelectFilter({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: readonly string[];
  onChange: (s: string) => void;
}) {
  return (
    <label className="filter">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">All</option>
        {options.map((o) => (
          <option key={o}>{o}</option>
        ))}
      </select>
    </label>
  );
}
export function Utilization({
  value,
  low,
}: {
  value: string | number;
  low: boolean;
}) {
  return (
    <div className="utilization">
      <span className={low ? "low" : ""}>
        {Number(value).toFixed(1)}%{low && " · Low"}
      </span>
      <div className="track">
        <div
          className={low ? "bar low-bar" : "bar"}
          style={{ width: `${Math.max(0, Math.min(100, Number(value)))}%` }}
        />
      </div>
    </div>
  );
}
