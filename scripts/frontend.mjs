import {readFileSync} from "node:fs";
import {spawn} from "node:child_process";
import {resolve} from "node:path";
const values=Object.fromEntries(readFileSync(".env","utf8").trim().split(/\r?\n/).map(line=>line.split("=",2)));
const child=spawn(process.execPath,[resolve("frontend/node_modules/next/dist/bin/next"),process.argv[2]||"dev","--hostname","127.0.0.1"],{cwd:resolve("frontend"),stdio:"inherit",env:{...process.env,SESSION_SECRET:values.SESSION_SECRET,APP_URL:"http://localhost:3000",OIDC_ISSUER:"http://localhost:8080/realms/axion",OIDC_INTERNAL_URL:"http://localhost:8080/realms/axion",BACKEND_URL:"http://127.0.0.1:8000"}});
child.on("exit",code=>process.exit(code??1));
