import {defineConfig} from "@playwright/test";
export default defineConfig({testDir:"./tests",fullyParallel:false,retries:process.env.CI?1:0,use:{baseURL:"http://localhost:3000",trace:"retain-on-failure"},webServer:{command:"node ../scripts/frontend.mjs start",cwd:process.cwd(),url:"http://localhost:3000",reuseExistingServer:!process.env.CI,timeout:120000}});
