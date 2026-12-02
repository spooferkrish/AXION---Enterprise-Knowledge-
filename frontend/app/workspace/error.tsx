"use client";
export default function WorkspaceError({reset}:{reset:()=>void}){return <main id="main" className="onboarding"><h1>This view could not open</h1><p>Retry the view. If a save was interrupted, reload the inventory before submitting it again.</p><button className="button" onClick={reset}>Retry view</button></main>}
