import { NextRequest, NextResponse } from "next/server";
import {
  validateLead,
  verifyTurnstile,
  isHoneypotTripped,
  deliverLead,
} from "@/lib/leads";

export const runtime = "nodejs";

export async function POST(request: NextRequest) {
  let body: Record<string, unknown>;
  try {
    body = (await request.json()) as Record<string, unknown>;
  } catch {
    return NextResponse.json({ ok: false, error: "invalid_json" }, { status: 400 });
  }

  // 1. Honeypot — pretend success so bots don't learn anything.
  if (isHoneypotTripped(body)) {
    return NextResponse.json({ ok: true, submissionId: "SKIPPED" }, { status: 200 });
  }

  // 2. Validate.
  const { ok, errors, lead } = validateLead(body);
  if (!ok || !lead) {
    return NextResponse.json(
      { ok: false, error: "validation", fields: errors },
      { status: 422 },
    );
  }

  // 3. Cloudflare Turnstile (no-op if not configured).
  const ip =
    request.headers.get("cf-connecting-ip") ??
    request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() ??
    undefined;
  const human = await verifyTurnstile(lead.token, ip);
  if (!human) {
    return NextResponse.json({ ok: false, error: "turnstile" }, { status: 403 });
  }

  // 4. Deliver (email + sheet in parallel, graceful).
  const result = await deliverLead(lead);
  if (!result.delivered) {
    return NextResponse.json(
      { ok: false, error: "delivery", submissionId: result.submissionId },
      { status: 502 },
    );
  }

  return NextResponse.json(
    { ok: true, submissionId: result.submissionId },
    { status: 200 },
  );
}

export function GET() {
  return NextResponse.json({ ok: true, service: "leads", methods: ["POST"] });
}
