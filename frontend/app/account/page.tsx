"use client";
import {useEffect,useState} from "react";
import {api} from "@/lib/api";
export default function Account(){const [account,setAccount]=useState({id:"",email:""}),[error,setError]=useState("");useEffect(()=>{api<typeof account>("/me").then(setAccount).catch(e=>setError(e.message))},[]);return <main id="main" className="onboarding"><a className="button" href="/workspace">Back to workspace</a><h1>Your account</h1>{error&&<p role="alert">{error}</p>}<section className="panel"><p>{account.email}</p><p className="account-id">{account.id}</p><p className="muted">Share this AXION account ID with a company administrator to request workspace membership.</p></section></main>}
