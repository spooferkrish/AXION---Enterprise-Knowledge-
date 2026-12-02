"use client";
import {useState} from "react";
import {DiscoveryReport,type Report} from "./discovery-report";

export type Profile={schema_version:number;tenant:Record<string,unknown>;organization:Record<string,unknown>;
  employees:Record<string,unknown>;applications:Record<string,unknown>[];permissions:Record<string,unknown>[];
  data_sources:Record<string,unknown>[];workflows:Record<string,unknown>[];governance:Record<string,unknown>;
  discovery:{version:number;generated_at:string;report:Report}};
export type Version={id:string;version_number:number;approval_status:string;revision:number;created_at:string;
  approval_reason?:string;profile_snapshot:Profile};

function Values({value,names}:{value:unknown;names:Map<string,string>}){
  if(Array.isArray(value))return <>{!value.length&&<p className="muted">None recorded.</p>}{value.map((row,i)=><details className="profile-record" key={i}><summary>{typeof row==="object"&&row!==null?String(row.name||row.employee_code||"Recorded relationship"):String(row)}</summary><Values value={row} names={names}/></details>)}</>;
  if(value!==null&&typeof value==="object")return <dl>{Object.entries(value).filter(([key])=>!["tenant_id","id","revision","updated_at","archived"].includes(key)).map(([key,item])=><div key={key}><dt>{key==="fact_metadata"?"Evidence at generation":key.replaceAll("_"," ")}</dt><dd>{typeof item==="object"&&item!==null?<Values value={item} names={names}/>:item===null||item===""?"Not recorded":typeof item==="boolean"?(item?"Yes":"No"):names.get(String(item))||String(item)}</dd></div>)}</dl>;
  return <span>{names.get(String(value))||String(value??"Not recorded")}</span>;
}
export function ProfileViewer({version}:{version:Version}){
 const [section,setSection]=useState("Report");const profile=version.profile_snapshot,names=new Map<string,string>();
 function index(value:unknown){if(Array.isArray(value)){value.forEach(index)}else if(value&&typeof value==="object"){const row=value as Record<string,unknown>;if(typeof row.id==="string"&&typeof row.name==="string")names.set(row.id,row.name);Object.values(row).forEach(index)}}
 index(profile);
 const sections:Record<string,unknown>={Company:profile.tenant,Organization:profile.organization,People:profile.employees,
   Applications:profile.applications,Access:profile.permissions,"Data sources":profile.data_sources,
   Workflows:profile.workflows,Governance:profile.governance};
 return <section className="panel"><div className="title-row"><h2>Version {version.version_number}</h2><span className={"pill "+version.approval_status}>{version.approval_status}</span></div>
 <p className="muted">Generated {new Date(profile.discovery.generated_at).toLocaleString()}. Approval preserves the verification state of every fact.</p>
 <div className="tabs profile-tabs" aria-label="Profile sections">{["Report",...Object.keys(sections)].map(name=><button key={name} aria-pressed={section===name} onClick={()=>setSection(name)}>{name}</button>)}</div>
 {section==="Report"?<DiscoveryReport report={profile.discovery.report}/>:<Values value={sections[section]} names={names}/>}</section>;
}
