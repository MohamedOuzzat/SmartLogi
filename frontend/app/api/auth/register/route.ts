import { openSession } from "@/lib/server";

export async function POST(req: Request) {
  return openSession(req, "/auth/register", { headers: { "content-type": "application/json" }, body: await req.text() });
}
