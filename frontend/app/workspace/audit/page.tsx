"use client";
import {useEffect,useState} from "react";
import {api} from "@/lib/api";
import {useWorkspace} from "@/components/workspace-shell";
type Event={id:string;created_at:string;actor_id:string;action:string;resource_type:string;resource_id:string;details:Record<string,unknown>};
export default function Audit(){
 const {tenant}=useWorkspace(),[rows,setRows]=useState<Event[]>([]),[offset,setOffset]=useState(0),[total,setTotal]=useState(0),[error,setError]=useState("");
 useEffect(()=>{const controller=new AbortController();api<{items:Event[];total:number}>("/tenants/"+tenant.id+"/audit-events?limit=50&offset="+offset,{signal:controller.signal}).then(data=>{setRows(data.items);setTotal(data.total);setError("")}).catch(e=>{if(e.name!=="AbortError")setError(e.message)});return()=>controller.abort()},[tenant.id,offset]);
 return <><h1>Audit history</h1><p className="lede">Append-only records of workspace changes, decisions, and profile exports.</p>{error&&<p role="alert" className="notice error">{error}</p>}<div className="table-frame"><table><thead><tr><th>Time</th><th>Action</th><th>Actor</th><th>Resource</th><th>Details</th></tr></thead><tbody>{rows.map(row=><tr key={row.id}><td>{new Date(row.created_at).toLocaleString()}</td><td>{row.action}</td><td>{row.actor_id||"System"}</td><td>{row.resource_type}<div className="small">{row.resource_id}</div></td><td>{JSON.stringify(row.details)}</td></tr>)}</tbody></table>{!rows.length&&<p className="empty">No audit events available.</p>}</div><div className="pagination"><button className="button" disabled={!offset} onClick={()=>setOffset(offset-50)}>Previous</button><span>{total?offset+1:0}–{Math.min(offset+50,total)} of {total}</span><button className="button" disabled={offset+50>=total} onClick={()=>setOffset(offset+50)}>Next</button></div></>;
}
