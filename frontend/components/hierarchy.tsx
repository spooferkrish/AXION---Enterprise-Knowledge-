"use client";
import {useEffect,useState} from "react";
import {ReactFlow,Controls,Background,type Connection} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import {api} from "@/lib/api";
import type {InventoryRow,InventorySpec} from "./inventory";
export function Hierarchy({spec,base,refresh,revision}:{spec:InventorySpec;base:string;refresh:()=>Promise<void>;revision:InventoryRow[]}){
  const [rows,setRows]=useState<InventoryRow[]>([]),[error,setError]=useState("");
  useEffect(()=>{api<InventoryRow[]>(base+"/hierarchy/"+spec.path).then(setRows).catch(e=>setError(e.message))},[base,spec.path,revision]);
  const levels=new Map<number,number>();
  const nodes=rows.map(row=>{let depth=0,parent=row[spec.hierarchy_field!],seen=new Set<string>();while(parent&&depth<30&&!seen.has(String(parent))){seen.add(String(parent));depth++;parent=rows.find(r=>r.id===parent)?.[spec.hierarchy_field!]}const column=levels.get(depth)||0;levels.set(depth,column+1);return{id:row.id,data:{label:row.name||"Employee"},position:{x:column*220,y:depth*120}}});
  const edges=rows.filter(row=>row[spec.hierarchy_field!]&&rows.some(r=>r.id===row[spec.hierarchy_field!])).map(row=>({id:row.id,source:String(row[spec.hierarchy_field!]),target:row.id}));
  async function connect(connection:Connection){const row=rows.find(r=>r.id===connection.target);if(!row)return;try{const body=Object.fromEntries(Object.keys(spec.schema.properties).map(key=>[key,row[key]]));body[spec.hierarchy_field!]=connection.source;body.revision=row.revision;await api(base+"/"+spec.path+"/"+row.id,{method:"PUT",body:JSON.stringify(body)});setError("");await refresh()}catch(e){setError((e as Error).message)}}
  return <section aria-label={spec.label+" hierarchy"}>{error&&<p role="alert" className="error">{error}</p>}<p className="small muted">Connect a parent to a child to update its reporting relationship. Edit the record to remove a parent.</p><div className="diagram"><ReactFlow nodes={nodes} edges={edges} onConnect={connect} fitView nodesDraggable={false} deleteKeyCode={null} colorMode="dark"><Background/><Controls/></ReactFlow></div></section>
}
