"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect } from "react";

import { useApi } from "@/lib/useApi";

export function ResolveLink() {
  const { gtin, batch } = useParams<{ gtin: string; batch: string }>();
  const router = useRouter();
  const { data, error } = useApi<{ id: string }>(
    `/public/passports/by-gtin/${encodeURIComponent(gtin)}/${encodeURIComponent(batch)}`,
  );

  useEffect(() => {
    if (data) router.replace(`/passports/${data.id}`);
  }, [data, router]);

  return <p className="m-auto p-8 text-muted">{error ?? "Opening passport…"}</p>;
}
