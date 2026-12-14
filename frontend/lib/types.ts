export const EMPLOYMENT = ["Active", "Inactive"] as const;
export const ASSET_CATEGORIES = [
  "Laptop",
  "Desktop",
  "Mobile Phone",
  "Monitor",
  "Networking Equipment",
  "Accessories",
  "Other",
] as const;
export const ASSET_STATUSES = [
  "Available",
  "Assigned",
  "Under Maintenance",
  "Retired",
] as const;
export const SUB_CATEGORIES = [
  "Productivity Software",
  "Cloud Infrastructure",
  "Artificial Intelligence",
  "Developer Tools",
  "Security",
  "Domain and Hosting",
  "Communication",
  "Other",
] as const;
export const BILLING = [
  "Monthly",
  "Quarterly",
  "Half-Yearly",
  "Yearly",
] as const;
export const SUB_STATUSES = ["Active", "Expired", "Cancelled"] as const;
export type Money = string | number;
export interface Employee {
  id: number;
  employee_id: string;
  employee_name: string;
  email: string;
  department: string;
  employment_status: (typeof EMPLOYMENT)[number];
  created_at: string;
  updated_at: string;
}
export interface Asset {
  id: number;
  asset_code: string;
  asset_name: string;
  asset_category: (typeof ASSET_CATEGORIES)[number];
  brand: string;
  model: string;
  serial_number: string;
  purchase_date: string;
  purchase_price: Money;
  warranty_expiry_date: string;
  asset_status: (typeof ASSET_STATUSES)[number];
  assigned_employee_id: number | null;
  assigned_employee: Pick<
    Employee,
    "id" | "employee_id" | "employee_name" | "department"
  > | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}
export interface Subscription {
  id: number;
  subscription_name: string;
  service_provider: string;
  subscription_category: (typeof SUB_CATEGORIES)[number];
  subscription_cost: Money;
  billing_cycle: (typeof BILLING)[number];
  subscription_start_date: string;
  next_renewal_date: string;
  total_licenses: number;
  used_licenses: number;
  subscription_status: (typeof SUB_STATUSES)[number];
  auto_renewal: boolean;
  notes: string | null;
  monthly_equivalent_cost: Money;
  annual_equivalent_cost: Money;
  unused_licenses: number;
  license_utilization: Money;
  estimated_monthly_unused_license_cost: Money;
  low_utilization: boolean;
  created_at: string;
  updated_at: string;
}
export interface Summary {
  total_it_assets: number;
  assigned_assets: number;
  available_assets: number;
  assets_under_maintenance: number;
  total_asset_purchase_value: Money;
  active_subscriptions: number;
  estimated_monthly_subscription_expenses: Money;
  estimated_annual_subscription_expenses: Money;
  subscriptions_renewing_within_30_days: number;
  warranties_expiring_within_30_days: number;
  total_unused_licenses: number;
  estimated_monthly_unused_license_cost: Money;
}
export interface Expense {
  name: string;
  monthly_cost: Money;
  annual_cost: Money;
}
export interface Distribution {
  name: string;
  count: number;
}
export interface Expenses {
  currency: string;
  total_monthly_cost: Money;
  total_annual_cost: Money;
  estimated_monthly_unused_license_cost: Money;
  expenses_by_category: Expense[];
  expenses_by_provider: Expense[];
  assets_by_category: Distribution[];
  assets_by_status: Distribution[];
  license_utilization: {
    subscription_id: number;
    subscription_name: string;
    total_licenses: number;
    used_licenses: number;
    unused_licenses: number;
    utilization_percentage: Money;
    low_utilization: boolean;
  }[];
}
export interface Upcoming {
  from_date: string;
  to_date: string;
  upcoming_renewals: Subscription[];
  upcoming_warranty_expirations: Asset[];
}
