import { NextResponse } from "next/server";
import { cookieOptions, startLogin } from "@/lib/auth";
export async function GET() {
  try {
    const {url,cookie}=await startLogin();
    const response=NextResponse.redirect(url);
    response.cookies.set("axion_login",cookie,{...cookieOptions,maxAge:600});
    return response;
  } catch {
    return NextResponse.json({detail:"Sign-in service is not ready. Please retry shortly."},{status:503});
  }
}
