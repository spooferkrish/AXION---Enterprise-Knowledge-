import {mkdirSync,openSync,closeSync,renameSync,unlinkSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {resolve,join} from "node:path";
const directory=resolve(".backups",new Date().toISOString().replaceAll(":","-").replaceAll(".","-"));
mkdirSync(directory,{recursive:true,mode:0o700});
for(const database of ["axion","keycloak"]){
  const file=join(directory,database+".dump"),partial=file+".partial";
  const descriptor=openSync(partial,"wx",0o600);
  // Forced RLS also restricts table owners; coordinated whole-instance backups require the local DBA.
  const result=spawnSync("docker",["compose","exec","-T","postgres","pg_dump","-U","postgres","-Fc",database],{stdio:["ignore",descriptor,"inherit"]});
  closeSync(descriptor);
  if(result.status!==0){unlinkSync(partial);throw new Error("Backup failed for "+database)}
  renameSync(partial,file);
}
console.log("Database backups complete: "+directory);
