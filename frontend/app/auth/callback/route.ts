import { NextRequest, NextResponse } from "next/server";
import { cookieOptions, finishLogin, seal } from "@/lib/auth";
export async function GET(request:NextRequest) {
  try {
    const session=await finishLogin(request.nextUrl,request.cookies.get("axion_login")?.value);
    const response=NextResponse.redirect(new URL("/workspace",process.env.APP_URL||request.url));
    response.cookies.set("axion_session",await seal(session,28800),{...cookieOptions,maxAge:28800});
    response.cookies.delete("axion_login");
    return response;
  } catch {
    const response=NextResponse.json({detail:"Sign-in could not be verified. Start sign-in again."},{status:401});
    response.cookies.delete("axion_login");
    return response;
  }
}
