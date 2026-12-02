import {openSync,closeSync,existsSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {resolve,join} from "node:path";
if(!process.argv[2])throw new Error("Pass the backup directory printed by scripts/backup.mjs");
const directory=resolve(process.argv[2]);
for(const database of ["axion","keycloak"])if(!existsSync(join(directory,database+".dump")))throw new Error("Both database archives are required");
function run(args,input){
  const result=spawnSync("docker",["compose","exec","-T","postgres",...args],{stdio:[input??"ignore","pipe","pipe"],encoding:"utf8"});
  if(result.status!==0)throw new Error("Recovery check failed during "+args[0]+". Original databases are unchanged.");
  return result.stdout.trim();
}
const suffix=Date.now().toString();
for(const [database,owner] of [["axion","axion_owner"],["keycloak","keycloak_owner"]]){
  const target="axion_recovery_"+database+"_"+suffix;
  let created=false;
  try{
    run(["createdb","-U","postgres","-O",owner,target]);created=true;
    const descriptor=openSync(join(directory,database+".dump"),"r");
    try{run(["pg_restore","-U","postgres","--exit-on-error","-d",target],descriptor)}finally{closeSync(descriptor)}
    const query=database==="axion"?"SELECT json_build_object('tenants',(SELECT count(*) FROM tenants),'employees',(SELECT count(*) FROM employees),'profiles',(SELECT count(*) FROM dep_versions),'facts',(SELECT count(*) FROM dep_facts),'audit_events',(SELECT count(*) FROM audit_events))":"SELECT json_build_object('users',(SELECT count(*) FROM user_entity),'realms',(SELECT count(*) FROM realm))";
    console.log(database+" restored successfully: "+run(["psql","-U","postgres","-d",target,"-Atc",query]));
  }finally{
    // Only the disposable database created above is removed, even when verification fails.
    if(created)run(["dropdb","-U","postgres",target]);
  }
}
console.log("Recovery check passed; original databases preserved.");
