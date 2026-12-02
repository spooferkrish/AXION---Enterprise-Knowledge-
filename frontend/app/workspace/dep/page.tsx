"use client";
import {useEffect,useState} from "react";
import {api} from "@/lib/api";
import {useWorkspace} from "@/components/workspace-shell";
import {ProfileViewer,type Version} from "@/components/profile-viewer";
type Summary=Pick<Version,"id"|"version_number"|"approval_status"|"created_at"|"revision">;
export default function Profiles(){
 const {tenant}=useWorkspace(),base="/tenants/"+tenant.id+"/dep-versions";
 const [rows,setRows]=useState<Summary[]>([]),[total,setTotal]=useState(0),[offset,setOffset]=useState(0),
 [version,setVersion]=useState<Version|null>(null),[reason,setReason]=useState(""),[decision,setDecision]=useState("approved"),[busy,setBusy]=useState(false),[error,setError]=useState("");
 async function load(){const data=await api<{items:Summary[];total:number}>(base+"?offset="+offset);setRows(data.items);setTotal(data.total)}
 useEffect(()=>{load().catch(e=>setError(e.message))},[base,offset]);
 async function generate(){setBusy(true);setError("");try{setVersion(await api<Version>(base,{method:"POST",body:"{}"}));await load()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 async function review(event:React.FormEvent){event.preventDefault();if(!version)return;setBusy(true);setError("");try{setVersion(await api(base+"/"+version.id+"/approval",{method:"POST",body:JSON.stringify({decision,reason,revision:version.revision})}));setReason("");await load()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 return <><div className="page-title"><div><h1>Environment profiles</h1><p className="lede">Preserve and review a specific version of your company environment.</p></div>{tenant.role!=="viewer"&&<button className="button primary" disabled={busy} onClick={generate}>{busy?"Working…":"Generate DEP"}</button>}</div>
 {error&&<p className="notice error" role="alert">{error}</p>}
 <div className="table-frame"><table><thead><tr><th>Version</th><th>Generated</th><th>Approval</th><th>Review</th></tr></thead><tbody>{rows.map(row=><tr key={row.id}><td>{row.version_number}</td><td>{new Date(row.created_at).toLocaleString()}</td><td><span className={"pill "+row.approval_status}>{row.approval_status}</span></td><td><button className="button" onClick={()=>api<Version>(base+"/"+row.id).then(setVersion).catch(e=>setError(e.message))}>View version {row.version_number}</button></td></tr>)}</tbody></table>{!rows.length&&<p className="empty">{tenant.role==="viewer"?"No approved profiles are available yet.":"No profiles generated yet."}</p>}</div>
 {total>20&&<div className="pagination"><button className="button" disabled={!offset} onClick={()=>setOffset(offset-20)}>Previous</button><span>{offset+1}–{Math.min(offset+20,total)} of {total}</span><button className="button" disabled={offset+20>=total} onClick={()=>setOffset(offset+20)}>Next</button></div>}
 {version&&<><div className="toolbar"><a className="button" href={"/api"+base+"/"+version.id+"/export?format=json"}>Export JSON</a><a className="button" href={"/api"+base+"/"+version.id+"/export?format=pdf"}>Export PDF</a></div><ProfileViewer key={version.id} version={version}/>{tenant.role==="admin"&&<form className="panel field-grid" onSubmit={review}><label>Profile decision<select value={decision} onChange={e=>setDecision(e.target.value)}><option value="approved">Approve with documented verification states and gaps</option><option value="rejected">Reject</option></select></label><label>Review reason<textarea required maxLength={4000} value={reason} onChange={e=>setReason(e.target.value)}/></label><div><button className="button primary" disabled={busy}>Save profile decision</button></div></form>}</>}
 </>;
}
