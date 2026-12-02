import {defineConfig} from "@playwright/test";
import {resolve} from "node:path";
const root=resolve(process.cwd(),"..");
export default defineConfig({
  testDir:"./tests",globalSetup:"./tests/global-setup.ts",fullyParallel:false,workers:1,retries:process.env.CI?1:0,timeout:180000,expect:{timeout:30000},
  use:{baseURL:"http://localhost:3000",channel:process.platform==="win32"?"msedge":undefined,trace:"off",screenshot:"only-on-failure"},
  webServer:[
    {command:"node scripts/backend.mjs serve-test",cwd:root,url:"http://127.0.0.1:8000/health",reuseExistingServer:!process.env.CI,timeout:120000},
    {command:"node scripts/frontend.mjs start",cwd:root,url:"http://localhost:3000",reuseExistingServer:!process.env.CI,timeout:120000}
  ]
});
