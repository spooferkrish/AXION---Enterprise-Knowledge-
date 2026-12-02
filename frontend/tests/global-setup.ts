export default async function waitForIdentityProvider(){
  const deadline=Date.now()+180000;
  while(Date.now()<deadline){
    try{
      const response=await fetch("http://localhost:8080/realms/axion/.well-known/openid-configuration",{signal:AbortSignal.timeout(5000)});
      if(response.ok&&(await response.json()).issuer==="http://localhost:8080/realms/axion")return;
    }catch{}
    await new Promise(resolve=>setTimeout(resolve,1000));
  }
  throw new Error("Keycloak did not become ready on localhost:8080 within three minutes");
}
