import { NextResponse } from "next/server";

const BACKEND = "http://127.0.0.1:8000";

export async function GET() {
  const r = await fetch(`${BACKEND}/threads`, { cache: "no-store" });
  const text = await r.text();
  return new NextResponse(text, {
    status: r.status,
    headers: { "Content-Type": r.headers.get("content-type") ?? "application/json" },
  });
}

export async function POST() {
  const r = await fetch(`${BACKEND}/threads`, { method: "POST" });
  const text = await r.text();
  return new NextResponse(text, {
    status: r.status,
    headers: { "Content-Type": r.headers.get("content-type") ?? "application/json" },
  });
}

