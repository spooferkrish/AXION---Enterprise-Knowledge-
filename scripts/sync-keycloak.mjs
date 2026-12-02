import {readFileSync} from "node:fs";
// Realm imports apply only on first boot. Sync the local public client without touching users.
const values=Object.fromEntries(readFileSync(".env","utf8").trim().split(/\r?\n/).map(line=>line.split("=",2)));
const base="http://localhost:8080";
async function checked(response){if(!response.ok)throw new Error("Keycloak configuration failed: HTTP "+response.status);return response;}
const token=await (await checked(await fetch(base+"/realms/master/protocol/openid-connect/token",{method:"POST",body:new URLSearchParams({grant_type:"password",client_id:"admin-cli",username:"admin",password:values.KEYCLOAK_ADMIN_PASSWORD})}))).json();
const headers={Authorization:"Bearer "+token.access_token,"Content-Type":"application/json"};
const clients=await (await checked(await fetch(base+"/admin/realms/axion/clients?clientId=axion-web",{headers}))).json();
if(clients.length!==1)throw new Error("Expected the AXION public client");
const desired=JSON.parse(readFileSync("infra/keycloak/axion-realm.json","utf8")).clients.find(client=>client.clientId==="axion-web");
await checked(await fetch(base+"/admin/realms/axion/clients/"+clients[0].id,{method:"PUT",headers,body:JSON.stringify({...clients[0],...desired})}));
console.log("Local AXION public client synchronized; users preserved.");
