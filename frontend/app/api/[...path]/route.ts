import { NextRequest, NextResponse } from "next/server";
import { accessSession, originAllowed } from "@/lib/auth";

async function proxy(request:NextRequest, context:{params:Promise<{path:string[]}>}) {
  if(!["GET","HEAD"].includes(request.method)&&!originAllowed(request))
    return NextResponse.json({detail:"Origin rejected"},{status:403});
  const session=await accessSession();
  if(!session)return NextResponse.json({detail:"Sign in required"},{status:401});
  const {path}=await context.params;
  if(path.some(segment=>!segment||segment==="."||segment===".."||segment.includes("/")||segment.includes("\\")))
    return NextResponse.json({detail:"Invalid path"},{status:400});
  const target=(process.env.BACKEND_URL||"http://localhost:8000")+"/api/"+path.map(encodeURIComponent).join("/")+request.nextUrl.search;
  const headers=new Headers({Authorization:"Bearer "+session.access_token});
  const contentType=request.headers.get("content-type");
  if(contentType)headers.set("content-type",contentType);
  const length=Number(request.headers.get("content-length")||0);
  if(length>5*1024*1024)return NextResponse.json({detail:"Upload limit is 5 MB"},{status:413});
  try {
    const body=["GET","HEAD"].includes(request.method)?undefined:await request.arrayBuffer();
    if(body&&body.byteLength>5*1024*1024)return NextResponse.json({detail:"Upload limit is 5 MB"},{status:413});
    const upstream=await fetch(target,{method:request.method,headers,body,cache:"no-store",redirect:"error",signal:AbortSignal.timeout(60000)});
    const responseHeaders=new Headers({"Cache-Control":"no-store"});
    for(const name of ["content-type","content-disposition"]) {
      const value=upstream.headers.get(name);if(value)responseHeaders.set(name,value);
    }
    return new NextResponse(upstream.body,{status:upstream.status,headers:responseHeaders});
  } catch { return NextResponse.json({detail:"AXION API is temporarily unavailable"},{status:503}); }
}
export {proxy as GET,proxy as POST,proxy as PUT,proxy as PATCH,proxy as DELETE};
