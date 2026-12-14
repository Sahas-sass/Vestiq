/**
 * Placeholder figures for the dashboard until the carbon and compliance APIs exist.
 * Everything built from this file is labelled "Sample data" in the UI.
 */

export type MonthlyEmissions = { month: string; scope2: number; scope3: number }; // tonnes CO2e
export type ReadinessCheck = { title: string; detail: string; passed: boolean };

export const SAMPLE_EMISSIONS: MonthlyEmissions[] = [
  { month: "Aug", scope2: 34.1, scope3: 12.6 },
  { month: "Sep", scope2: 32.8, scope3: 11.2 },
  { month: "Oct", scope2: 33.5, scope3: 9.8 },
  { month: "Nov", scope2: 30.9, scope3: 8.1 },
];

export const SAMPLE_CHECKS: ReadinessCheck[] = [
  { title: "GRS certificate missing", detail: "Upload it to back the recycled fabric claim.", passed: false },
  { title: "Electricity data", detail: "November bill covers Scope 2.", passed: true },
  { title: "Fibre composition", detail: "Stated on the fabric invoice.", passed: true },
  { title: "Country of origin", detail: "Stated on the fabric invoice.", passed: true },
];
