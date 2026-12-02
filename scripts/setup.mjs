import {existsSync, writeFileSync} from "node:fs";
import {randomBytes} from "node:crypto";
if (existsSync(".env")) { console.log(".env already exists; preserved."); process.exit(0); }
const secret = () => randomBytes(32).toString("hex");
const values = Object.fromEntries(["POSTGRES_PASSWORD","AXION_OWNER_PASSWORD","AXION_APP_PASSWORD","KEYCLOAK_DB_PASSWORD","KEYCLOAK_ADMIN_PASSWORD","SESSION_SECRET"].map(k => [k,secret()]));
writeFileSync(".env", Object.entries(values).map(([k,v])=>k+"="+v).join("\n")+"\n");
console.log("Created .env with local secrets. Keep it private. Run docker compose up --build.");
