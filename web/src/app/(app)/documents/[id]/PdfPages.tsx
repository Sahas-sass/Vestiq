"use client";

import { useEffect, useRef, useState } from "react";

const MAX_PAGES = 10;
const PAGE_WIDTH = 1400; // pixels, sharp on high-resolution screens

/** Draws the PDF itself. An iframe stays blank when the browser is set to download PDFs. */
export function PdfPages({ url, title }: { url: string; title: string }) {
  const container = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"loading" | "done" | "failed">("loading");
  const [pageCount, setPageCount] = useState(0);

  useEffect(() => {
    let cancelled = false;
    let destroy: (() => Promise<void>) | undefined;

    async function draw() {
      const pdfjs = await import("pdfjs-dist");
      if (cancelled) return;
      pdfjs.GlobalWorkerOptions.workerSrc = new URL(
        "pdfjs-dist/build/pdf.worker.min.mjs",
        import.meta.url,
      ).toString();
      const task = pdfjs.getDocument({ url });
      destroy = () => task.destroy();
      const pdf = await task.promise;

      const pages: HTMLCanvasElement[] = [];
      for (let number = 1; number <= Math.min(pdf.numPages, MAX_PAGES); number++) {
        const page = await pdf.getPage(number);
        const viewport = page.getViewport({ scale: PAGE_WIDTH / page.getViewport({ scale: 1 }).width });
        const canvas = document.createElement("canvas");
        canvas.width = viewport.width;
        canvas.height = viewport.height;
        canvas.className = "block w-full rounded-xl border border-line";
        await page.render({ canvas, viewport }).promise;
        pages.push(canvas);
      }
      if (cancelled) return;
      container.current?.replaceChildren(...pages);
      setPageCount(pdf.numPages);
      setState("done");
    }

    draw().catch(() => {
      if (!cancelled) setState("failed");
    });
    return () => {
      cancelled = true;
      void destroy?.();
    };
  }, [url]);

  return (
    <>
      {state === "loading" && <p className="text-muted">Loading preview…</p>}
      {state === "failed" && (
        <p className="text-sm text-muted">We could not show a preview. Download the file to check it.</p>
      )}
      <div ref={container} role="img" aria-label={title} className="space-y-3" hidden={state !== "done"} />
      {pageCount > MAX_PAGES && (
        <p className="mt-3 text-sm text-muted">
          Showing the first {MAX_PAGES} of {pageCount} pages. Download the file to see the rest.
        </p>
      )}
    </>
  );
}
