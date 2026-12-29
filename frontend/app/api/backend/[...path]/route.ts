import { cookies } from "next/headers";
import { NextResponse, type NextRequest } from "next/server";
import { API_URL, COOKIE } from "@/lib/server";

/** Same-origin proxy to FastAPI: adds the Bearer token from the cookie. */
async function proxy(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  if (path.some((p) => p === "." || p === "..")) return NextResponse.json({ message: "Chemin invalide" }, { status: 400 });
  const headers = new Headers();
  const type = req.headers.get("content-type");
  if (type) headers.set("content-type", type);
  const token = (await cookies()).get(COOKIE)?.value;
  if (token) headers.set("authorization", `Bearer ${token}`);
  const url = `${API_URL}/${path.map(encodeURIComponent).join("/")}${req.nextUrl.search}`;
  try {
    const r = await fetch(url, {
      method: req.method,
      headers,
      body: req.method === "GET" ? undefined : await req.arrayBuffer(),
      cache: "no-store",
    });
    return new NextResponse(r.status === 204 ? null : await r.arrayBuffer(), {
      status: r.status,
      headers: { "content-type": r.headers.get("content-type") ?? "application/json" },
    });
  } catch {
    return NextResponse.json({ message: "L'API ne répond pas. Démarrez le serveur FastAPI puis réessayez." }, { status: 502 });
  }
}

export { proxy as GET, proxy as POST, proxy as PUT, proxy as PATCH, proxy as DELETE };
