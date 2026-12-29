import { openSession } from "@/lib/server";

export async function POST(req: Request) {
  const { email, password } = await req.json();
  return openSession(req, "/auth/login", { body: new URLSearchParams({ username: email, password }) });
}
