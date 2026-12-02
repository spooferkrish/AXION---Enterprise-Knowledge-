import { NextResponse } from "next/server";
import { originAllowed } from "@/lib/auth";
export async function POST(request:Request) {
  if(!originAllowed(request))return NextResponse.json({detail:"Origin rejected"},{status:403});
  const issuer=process.env.OIDC_ISSUER||"http://localhost:8080/realms/axion";
  const target=new URL(issuer+"/protocol/openid-connect/logout");
  target.searchParams.set("client_id","axion-web");
  target.searchParams.set("post_logout_redirect_uri",process.env.APP_URL||"http://localhost:3000");
  const response=NextResponse.redirect(target,303);
  response.cookies.delete("axion_session");
  response.cookies.delete("axion_login");
  return response;
}
