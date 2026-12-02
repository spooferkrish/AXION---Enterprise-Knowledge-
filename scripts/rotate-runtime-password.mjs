import {readFileSync,writeFileSync,renameSync,unlinkSync} from "node:fs";
import {randomBytes} from "node:crypto";
import {spawnSync} from "node:child_process";

const previous=readFileSync(".env","utf8");
if(!/^AXION_APP_PASSWORD=.+$/m.test(previous))throw new Error("Runtime password is missing from .env");
const password=randomBytes(32).toString("hex");
writeFileSync(".env.next",previous.replace(/^AXION_APP_PASSWORD=.+$/m,"AXION_APP_PASSWORD="+password),{mode:0o600});
const result=spawnSync("docker",["compose","exec","-T","postgres","psql","-U","postgres","-d","postgres","-v","ON_ERROR_STOP=1"],{
  input:"ALTER ROLE axion_app PASSWORD '"+password+"';\n",encoding:"utf8",windowsHide:true,
});
if(result.status!==0){unlinkSync(".env.next");throw new Error("Rotation failed; existing environment preserved. Ensure PostgreSQL is running.");}
renameSync(".env.next",".env");
console.log("Local runtime credential rotated. Recreate the backend container before using it.");
