import { NextResponse } from "next/server";

export const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";
export const COOKIE = "sdms_token";

/** Calls a FastAPI route that returns a JWT and keeps it in an httpOnly cookie:
 *  page scripts never see the token. */
export async function openSession(req: Request, path: string, init: RequestInit) {
  let r: Response;
  try {
    r = await fetch(`${API_URL}${path}`, { method: "POST", ...init });
  } catch {
    return NextResponse.json({ message: `L'API ne répond pas (${API_URL}). Démarrez le serveur FastAPI puis réessayez.` }, { status: 502 });
  }
  const body = await r.json().catch(() => ({ message: "Erreur du serveur. Consultez la console de l'API." }));
  if (!r.ok) return NextResponse.json(body, { status: r.status });
  const res = NextResponse.json({ ok: true });
  res.cookies.set(COOKIE, body.access_token, {
    httpOnly: true, sameSite: "lax", path: "/", maxAge: 60 * 60,
    secure: req.headers.get("x-forwarded-proto") === "https",
  });
  return res;
}
