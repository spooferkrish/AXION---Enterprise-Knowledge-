import "server-only";
import * as oidc from "openid-client";
import { EncryptJWT, jwtDecrypt } from "jose";
import { createHash } from "node:crypto";
import { cookies } from "next/headers";

type Login = { state: string; nonce: string; verifier: string };
type Session = { access_token: string; refresh_token?: string; expires_at: number };
const appUrl = () => process.env.APP_URL || "http://localhost:3000";
const issuer = () => process.env.OIDC_ISSUER || "http://localhost:8080/realms/axion";
export const cookieOptions = { httpOnly: true, sameSite: "lax" as const, secure: appUrl().startsWith("https://"), path: "/" };
function key() {
  const value=process.env.SESSION_SECRET;
  if(!value || value.length<32)throw new Error("SESSION_SECRET must have at least 32 characters");
  return createHash("sha256").update(value).digest();
}
export async function seal(data: Login | Session, seconds: number) {
  return new EncryptJWT({...data}).setProtectedHeader({alg:"dir",enc:"A256GCM"}).setIssuedAt().setExpirationTime(Math.floor(Date.now()/1000)+seconds).encrypt(key());
}
export async function unseal<T>(value?:string):Promise<T|null> {
  if(!value)return null;
  try { return (await jwtDecrypt(value,key(),{clockTolerance:5})).payload as T; } catch { return null; }
}
let configuration: Promise<oidc.Configuration> | undefined;
export function config() {
  if(!configuration)configuration=oidc.discovery(new URL(issuer()),process.env.OIDC_CLIENT_ID||"axion-web",undefined,oidc.None(),{
    execute: appUrl().startsWith("http://localhost:") ? [oidc.allowInsecureRequests] : undefined,
    [oidc.customFetch]: async (url,options) => {
      const internal=process.env.OIDC_INTERNAL_URL;
      return fetch(internal?String(url).replace(issuer(),internal):url, {...options,body:options.body instanceof Uint8Array?options.body.slice().buffer:options.body,cache:"no-store"});
    }
  }).catch(error=>{configuration=undefined;throw error});
  return configuration;
}
export async function startLogin() {
  const client=await config();
  const verifier=oidc.randomPKCECodeVerifier();
  const state=oidc.randomState(), nonce=oidc.randomNonce();
  const url=oidc.buildAuthorizationUrl(client,{redirect_uri:appUrl()+"/auth/callback",scope:"openid email profile",state,nonce,
    code_challenge:await oidc.calculatePKCECodeChallenge(verifier),code_challenge_method:"S256"});
  return {url, cookie:await seal({state,nonce,verifier},600)};
}
export async function finishLogin(url:URL,value?:string) {
  const pending=await unseal<Login>(value);
  if(!pending)throw new Error("Sign-in expired. Please try again.");
  url=new URL(appUrl()+"/auth/callback"+url.search);
  const tokens=await oidc.authorizationCodeGrant(await config(),url,{pkceCodeVerifier:pending.verifier,expectedState:pending.state,expectedNonce:pending.nonce});
  return toSession(tokens);
}
function toSession(tokens: oidc.TokenEndpointResponse & oidc.TokenEndpointResponseHelpers, previous?:Session):Session {
  return {access_token:tokens.access_token,refresh_token:tokens.refresh_token||previous?.refresh_token,
    expires_at:Math.floor(Date.now()/1000)+(tokens.expires_in||300)};
}
export async function accessSession():Promise<Session|null> {
  const jar=await cookies();
  const session=await unseal<Session>(jar.get("axion_session")?.value);
  if(!session)return null;
  if(session.expires_at>Date.now()/1000+30)return session;
  if(!session.refresh_token)return null;
  try {
    const tokens=await oidc.refreshTokenGrant(await config(),session.refresh_token);
    const next=toSession(tokens,session);
    jar.set("axion_session",await seal(next,28800),{...cookieOptions,maxAge:28800});
    return next;
  } catch { return null; }
}
export function originAllowed(request:Request) { return request.headers.get("origin")===new URL(appUrl()).origin; }
